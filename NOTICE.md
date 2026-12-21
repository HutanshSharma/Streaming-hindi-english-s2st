# Credits and rights

**This project builds on:**

| Work | By | Licence |
|---|---|---|
| Hibiki-Zero 3B (model, codec, tokenizer) | Kyutai | CC BY-NC-SA 4.0 |
| Hindi-to-English base checkpoint | Sarvam AI | CC BY-NC-SA 4.0 on its model card; the competition rules add limits |
| `moshi`, `hibiki-zero` (code libraries) | Kyutai | MIT |
| IndicVoices (Hindi speech and transcripts) | AI4Bharat | CC BY 4.0 |
| HiACC (Hindi-English code-switched speech) | the HiACC authors | CC BY 4.0 |

Text from IndicVoices and HiACC appears, translated into English, in `training_logs/`, `names_split/`,
`pair_manifests/` and `data_pipeline/audit/`. The Hindi speech in `demo/clips/` and in three of the four demo sessions
is from IndicVoices, joined and converted to 24 kHz mono. The crowd-noise recording was given to us by the competition's
judges as a test clip. Every other model and tool is listed in [data_card.md](data_card.md).

The training method follows *Simultaneous Speech-to-Speech Translation Without Aligned Data*, Labiausse et al., 2026
([arXiv:2602.11072](https://arxiv.org/abs/2602.11072)).

Logos and product names belong to their owners. This is not an official Sarvam AI or Kyutai project.
