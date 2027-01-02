"""Fala qualquer texto com a voz do dono do canal, continuando uma gravação real dele (mesmo jeito, mesmo som).  Gerador: VoxCPM2 (licença Apache 2.0)

Fala vários trechos ao mesmo tempo (8 por vez custa quase o mesmo que 1).

Uso: python tools/voz_minha.py PASTA_MODELO PASTA_REF SAIDA TRABALHO.json [quantos por vez]
  TRABALHO.json = [[nome, texto, jeito, cfg, passos, semente], ...]   (jeito = gravação de PASTA_REF que serve de exemplo; o que ela diz está em DITO)
As gravações ficam só em build/ (ignorada pelo git).
"""
import json, os, sys, time, warnings
warnings.filterwarnings("ignore")
DITO = dict(
    normal="Tudo no lugar. Só que, nessa manhã, uma coisa bem pequena aconteceu. Ninguém tinha percebido, nem você. E foi aí que sua vida mudou pra sempre.",
    dia="Hoje era um dia igual aos outros. Você acorda, abre a janela, escuta os passarinhos e vai até a cozinha. Sua mãe já fez o café.",
    suspense="A sombra embaixo da porta se mexe. O relógio parou. O vento parou. Até os grilos ficaram quietos. Você estica a mão, e a maçaneta gira sozinha.",
    acao="Você pula a cerca, desvia da bicicleta, passa por baixo da mesa e quase derruba o bolo da vó. Cinco segundos! Quatro! Três! A rua inteira está olhando.",
    alegria="Isso! Todo mundo grita seu nome. Nossa, eu consegui! Eu consegui! Esse é o melhor dia da minha vida! Seus amigos jogam você pra cima.",
    triste="Ela sorri, mas não lembra o seu nome. Dói. Dói muito. Quando você era criança, ela sabia curar tudo só com um beijo.",
    carinho="Você queria voltar no tempo. Só mais um pouquinho, e ficar naquele abraço pra sempre. Uma lágrima cai. Você respira fundo e fala baixinho.",
    engracado="Um elefante dentro da geladeira? Ué, como é que ele entrou? Fecha a porta, conta até três e abre de novo. Ele continua lá, comendo seu iogurte.",
    canal2="Fica comigo até o fim, porque o final vai te surpreender. Gostou? Então deixa o like, se inscreve no canal e comenta aqui embaixo. O que você faria?")
MASC = [None]                                                           # quem é enchimento em cada trecho do lote (trechos têm tamanhos diferentes)


def prepara(torch):
    """deixa o modelo no formato leve e ensina a atenção a pular o enchimento"""
    for K in (torch.nn.Linear, torch.nn.Embedding):
        def leve(self, *a, _i=K.__init__, **k):
            k.setdefault("dtype", torch.bfloat16); _i(self, *a, **k)
        K.__init__ = leve
    import voxcpm.modules.minicpm4.model as MM; At = MM.MiniCPMAttention; sdpa = torch.nn.functional.scaled_dot_product_attention; velho = At.forward

    def qkv(s, h, pe):
        b, n = h.shape[0], h.shape[1]; f = lambda x, c: x.view(b, n, c, s.head_dim).transpose(1, 2); q, k, v = f(s.q_proj(h), s.num_heads), f(s.k_proj(h), s.num_key_value_heads), f(s.v_proj(h), s.num_key_value_heads)
        if pe is not None: q, k = MM.apply_rotary_pos_emb(q, k, *pe)
        return q.contiguous(), k.contiguous(), v.contiguous()

    def inteiro(s, hidden_states, position_emb, is_causal):
        h, pe = hidden_states, position_emb
        if not is_causal or MASC[0] is None: return velho(s, h, pe, is_causal)
        q, k, v = qkv(s, h, pe); b, _, n, _ = q.shape; m = torch.ones(n, n, dtype=torch.bool).tril()[None, None] & MASC[0][:, None, None, :n]; m = m | torch.eye(n, dtype=torch.bool)[None, None]
        return s.o_proj(sdpa(q, k, v, attn_mask=m, enable_gqa=True).transpose(1, 2).reshape(b, n, -1)), (k, v)

    def passo(s, hidden_states, position_emb, position_id, kv_cache):
        h, pe = hidden_states, position_emb; q, k, v = qkv(s, h[:, None], pe); p = int(position_id); K, V = kv_cache; K[:, :, p:p + 1], V[:, :, p:p + 1] = k, v; m = None if MASC[0] is None else MASC[0][:, None, None, :p + 1]
        return s.o_proj(sdpa(q, K[:, :, :p + 1].contiguous(), V[:, :, :p + 1].contiguous(), attn_mask=m, enable_gqa=True).transpose(1, 2).reshape(h.shape[0], -1))
    At.forward, At.forward_step = inteiro, passo


def sem_bf16():
    """este processador não faz contas em bf16 sozinho?"""
    try: f = open("/proc/cpuinfo").read()
    except OSError: return False
    return "amx_bf16" not in f and "avx512_bf16" not in f


def largo(torch, m):
    """processador sem bf16: as partes com muitas contas de uma vez passam para float32 (a mesma voz, umas 4 vezes mais rápido); o que anda passo a passo fica em bf16, para caber na memória"""
    import copy; D = torch.bfloat16; enc, dec = m.feat_encoder.float(), m.feat_decoder.float(); fe, sd = enc.forward, dec.solve_euler
    enc.forward = lambda x: fe(x.float()).to(D)
    dec.solve_euler = lambda x, t_span, mu, cond, cfg_value: sd(x=x.float(), t_span=t_span.float(), mu=mu.float(), cond=cond.float(), cfg_value=cfg_value).to(D)

    def comeco(M):
        """o começo de cada gravação (a voz de exemplo inteira de uma vez) passa por uma camada de trabalho em float32"""
        sobra = copy.deepcopy(M.layers[0]).float(); anda, velho = sobra.forward, M.forward

        def arruma(c):
            de, pra, curto = list(c.parameters()), list(sobra.parameters()), c.forward

            def frente(h, pe, causal):
                if h.shape[0] * h.shape[1] <= 48: return curto(h, pe, causal)
                for a, b in zip(pra, de): a.data.copy_(b.data)
                return anda(h.float(), pe, causal)
            c.forward = frente
        for c in M.layers: arruma(c)

        def tudo(inputs_embeds, is_causal=True): h, kv = velho(inputs_embeds, is_causal); return h.to(D), kv
        M.forward = tudo
    comeco(m.base_lm); comeco(m.residual_lm)


class Voz:
    def __init__(s, modelo, refs):
        import torch; s.t = torch; prepara(torch); from voxcpm import VoxCPM
        s.m = VoxCPM(modelo, enable_denoiser=False, optimize=False, device="cpu").tts_model; s.refs, s.ex = refs, {}; s.sr = s.m.sample_rate
        if sem_bf16(): largo(torch, s.m)

    def exemplo(s, jeito):
        if jeito not in s.ex:
            p = f"{s.refs}/{jeito}.wav"; g = f"{s.refs}/.pronto_{jeito}.pt"            # o exemplo já preparado fica guardado: cada rodada começa mais cedo
            if not (os.path.exists(g) and os.path.getmtime(g) > os.path.getmtime(p)): s.t.save((s.m._encode_wav(p, "right"), s.m._encode_wav(p, "left")), f"{g}.{os.getpid()}"); os.replace(f"{g}.{os.getpid()}", g)
            s.ex[jeito] = s.t.load(g, weights_only=True)
        return s.ex[jeito]

    def lote(s, L):
        """L = [(texto, jeito, cfg, passos, semente)] com cfg e passos iguais; devolve os sons, na mesma ordem"""
        if len(L) == 1: return s.lote(L * 2)[:1]                        # sozinho o processador fica lento
        t, m = s.t, s.m; D = t.bfloat16; P, Q = m.patch_size, m.audio_vae.latent_dim; IT = []
        with t.inference_mode():
            for tx, jt, *_ in L:
                a, b = s.exemplo(jt); k = t.LongTensor(m.text_tokenizer(DITO[jt] + " " + tx)); k = t.cat([k, t.tensor([m.audio_start_token])]).int(); rt, rf, rm, ra = m._make_ref_prefix(a, k.device); n, z = len(k), b.shape[0]; o = lambda q, v: t.full((q,), v, dtype=t.int32)
                IT.append((t.cat([rt, k, o(z, 0)]), t.cat([rf, t.zeros((n, P, Q)), b]), t.cat([rm, o(n, 1), o(z, 0)]), t.cat([ra, o(n, 0), o(z, 1)]), len(m.text_tokenizer(tx))))
            B, T = len(IT), max(len(i[0]) for i in IT); teto = max(int(i[4] * 6 + 10) for i in IT); val = t.zeros((B, T + teto + 2), dtype=t.bool); en = lambda j, v: t.stack([t.cat([t.zeros((T - len(i[j]), *i[j].shape[1:]), dtype=i[j].dtype), i[j]]) for i in IT]).to(v)
            for b, i in enumerate(IT): val[b, T - len(i[0]):] = True
            tok, fe, tm, am = en(0, t.int32), en(1, D), en(2, t.int32), en(3, t.int32); MASC[0] = val; cfg, passos = L[0][2], L[0][3]; G = [t.Generator().manual_seed(i) for i in [i[4] for i in L] + [0]]
            em = m.enc_to_lm_proj(m.feat_encoder(fe)); sc = m.config.lm_config.scale_emb if m.config.lm_config.use_mup else 1.0; h, kv = m.base_lm(inputs_embeds=tm[..., None] * (m.base_lm.embed_tokens(tok) * sc) + am[..., None] * em, is_causal=True); m.base_lm.setup_cache(B, T + teto + 2, "cpu", D); m.base_lm.kv_cache.fill_caches(kv)
            h = m.fsq_layer(h) * am[..., None] + h * tm[..., None]; lm = h[:, -1]; r, kv = m.residual_lm(inputs_embeds=m.fusion_concat_proj(t.cat((h, am[..., None] * em), -1)), is_causal=True); m.residual_lm.setup_cache(B, T + teto + 2, "cpu", D); m.residual_lm.kv_cache.fill_caches(kv); re = r[:, -1]; an = fe[:, -1]; S = [list(fe[b, -3:]) for b in range(B)]; vivo = list(range(B)); pronto = set(); F = m.feat_decoder
            ts = t.linspace(1, 0, passos + 1, dtype=D); ts = ts + (t.cos(t.pi / 2 * ts) - 1 + ts)
            for i in range(teto):
                z = t.cat([t.randn((1, F.in_channels, P), generator=G[b], dtype=D) for b in vivo]); y = F.solve_euler(x=z, t_span=ts, mu=t.cat((m.lm_to_dit_proj(lm), m.res_to_dit_proj(re)), -1), cond=an.transpose(1, 2).contiguous(), cfg_value=cfg).transpose(1, 2); c = m.enc_to_lm_proj(m.feat_encoder(y[:, None]))[:, 0]; an = y
                fim = m.stop_head(m.stop_actn(m.stop_proj(lm))).argmax(-1); q = []
                for j, b in enumerate(vivo):
                    if b == B or b in pronto: continue                  # só faz companhia
                    S[b].append(y[j])
                    if (i > 2 and fim[j] == 1) or len(S[b]) - 3 >= IT[b][4] * 6 + 10: pronto.add(b); continue
                    q.append(j)
                if not q: break
                if len(q) < len(vivo) and len(vivo) > 2:                # quem terminou sai do lote (nunca menos de 2)
                    q2 = q if len(q) > 1 else q * 2; x = t.tensor(q2); c, lm, an = c[x], lm[x], an[x]; MASC[0] = MASC[0][x]
                    for M in (m.base_lm, m.residual_lm): M.kv_cache.kv_cache = M.kv_cache.kv_cache[:, :, x].contiguous()
                    vivo = [vivo[j] for j in q] + ([] if len(q) > 1 else [B])
                p = t.tensor([m.base_lm.kv_cache.step()]); lm = m.fsq_layer(m.base_lm.forward_step(c, p)); re = m.residual_lm.forward_step(m.fusion_concat_proj(t.cat((lm, c), -1)), t.tensor([m.residual_lm.kv_cache.step()]))
            MASC[0] = None; sai = []
            for b in range(B):
                f = t.stack(S[b]).reshape(-1, Q).T[None].float()
                with m.audio_vae.streaming_decode() as d: w = t.cat([d.decode_chunk(f[..., i:i + 24]) for i in range(0, f.shape[-1], 24)], -1)[..., P * m._decode_chunk_size * 3:]      # aos pedaços: o mesmo som, com menos memória
                sai.append(w.reshape(-1).numpy())
        return sai


if __name__ == "__main__":
    import torch, soundfile as sf
    mod, refs, sai, trab = sys.argv[1:5]; B = int(sys.argv[5]) if len(sys.argv) > 5 else 8; torch.set_num_threads(int(os.environ.get("FIOS", 4))); os.makedirs(sai, exist_ok=True); t0 = time.time(); v = Voz(mod, refs); print("modelo pronto em %.0f s" % (time.time() - t0), v.sr, flush=True)
    N = lambda q: f"{sai}/{q[0]}__{q[2]}_{q[3]}_{q[4]}_{q[5]}.wav"; T = [q for q in json.load(open(trab)) if not os.path.exists(N(q))]
    for i in range(0, len(T), B):
        t0 = time.time(); g = T[i:i + B]; W = v.lote([q[1:] for q in g]); [sf.write(N(q), w, v.sr) for q, w in zip(g, W)]; print(f"{i + len(g)}/{len(T)}", " ".join(f"{q[0]}:{len(w) / v.sr:.1f}" for q, w in zip(g, W)), "s em", round(time.time() - t0, 1), flush=True)
