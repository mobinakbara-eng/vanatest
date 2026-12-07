# German ASR with exact word timestamps and correct brand/legal spelling (2025–2026)

Scope: a caption pipeline that needs exact word timing (word-by-word captions, jump cuts) and correct spelling of KfW, BAFA, Tilgungszuschuss, Effizienzhaus, GModG, VANA. Research date: 2026-12-07. Sources are web pages only. Nothing was downloaded or run.

## Published German WER benchmarks

### Takeaway
On public German read-speech sets (FLEURS, CoVoST-2, Common Voice), the leading open models score about 4–5% WER and sit very close together: Parakeet-TDT-0.6B-v3, Canary-1B-v2, Whisper large-v3 and Phi-4. These sets differ a lot from noisy real-world speech. ElevenLabs Scribe, by its own figures and in the Voxtral paper, does as well as or better than Whisper on German. The Open ASR Leaderboard puts Scribe v1 at 10.8% German WER, which is probably skewed by text normalization. No independent benchmark compares Scribe v2/v3, Deepgram Nova-3, AssemblyAI, Google Chirp 3 and Azure on the same German audio.

### Cited Findings
- **Open ASR Leaderboard paper (multilingual track, German average; punctuation and casing are stripped before scoring):** Phi-4-multimodal-instruct 4.50, Parakeet-TDT-0.6B-v3 4.90, Canary-1B-v2 4.96, Whisper large-v3 4.97, Voxtral Mini 3B 5.36, ElevenLabs Scribe v1 10.8. The German track comes from the multilingual sets FLEURS and CoVoST-2. The paper gives no German result for large-v3-turbo, Deepgram or AssemblyAI. It describes an English normalizer based on Whisper's and does not say how German text is normalized. — [Open ASR Leaderboard paper, arXiv 2510.06961v3](https://arxiv.org/html/2510.06961v3)
- **Papers-with-Code mirror of the German leaderboard:** parakeet-tdt-0.6b-v3 at about 4.02–4.12 and canary-1b-v2 at 4.06. This snapshot may be older than the live Hugging Face leaderboard. — [paperswithcode.co Open ASR German](https://paperswithcode.co/benchmark/open-asr-leaderboard-german)
- **Parakeet-TDT-0.6B-v3 model card, German:** FLEURS 5.04%, CoVoST 4.84% (greedy decoding, no LM). — [HF model card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3)
- **Canary/Parakeet v3 paper:** Parakeet-v3 averages 9.7% WER across 24 languages and has the highest throughput of all systems (RTFx about 3333). This is a multilingual average, not a German figure. — [arXiv 2509.14128](https://arxiv.org/html/2509.14128v2)
- **Voxtral paper (2025), as summarised in search results:** FLEURS German, Whisper large-v3 5.46 vs Scribe 4.78. Common Voice German, Whisper 6.25 vs Scribe 3.52. I did not fetch the full table myself. — [Voxtral, arXiv 2507.13264](https://arxiv.org/pdf/2507.13264)
- **ElevenLabs docs:** German is in Scribe v2's "Excellent (≤5% WER)" tier. ElevenLabs says Scribe v3 has "27% fewer word errors than Scribe v2 on FLEURS". Both claims are the vendor's own. — [ElevenLabs STT docs](https://elevenlabs.io/docs/overview/capabilities/speech-to-text)
- **German medical dialogue benchmark (Jan 2026, YouTube anamnesis dialogues with manual references; size not stated):** AssemblyAI Universal 2.99%, Voxtral Small 7.11%, Voxtral Mini 8.46%, Whisper large-v3 (distilled) 12.58% (the text also gives Whisper large-v3 as 12.6%), Deepgram Nova-2 14.33%, WhisperX-Base 21.51%. Nova-3, ElevenLabs, Google, Azure, Parakeet and Canary were not tested. — [arXiv 2601.19945](https://arxiv.org/html/2601.19945)
- **Code-switching benchmark (May 2026, German-English):** Deepgram Nova-3 scored 5.0% WER on German-English. The authors say this pair is one of the easiest in the benchmark and the figure does not compare with systems scored on all four pairs. Scribe v2 averaged 13.2% across four pairs. "All but one system" scored under 10% on German. — [arXiv 2605.19069](https://arxiv.org/pdf/2605.19069)
- **Deepgram's own German page:** gives only ">90% accuracy" and claims of ">50% lower WER than competitors". It names no competitors, datasets or German WER. — [Deepgram German benchmarks page](https://deepgram.com/learn/german-benchmarks)
- **Deepgram Nova-3 German:** launched September 2025. The changelog later lists "improved Nova-3 models for German". — [Deepgram announcement](https://deepgram.com/learn/deepgram-expands-nova-3-with-german-dutch-swedish-and-danish-support); [Deepgram changelog](https://developers.deepgram.com/changelog/speech-to-text-changelog)
- **AssemblyAI:** Universal-3 Pro supports six languages including German. Universal-2 is the fallback for other languages. — [AssemblyAI docs](https://assemblyai.com/docs/pre-recorded-audio)
- **Google Chirp 3:** de-DE is GA. — [Chirp 3 docs](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3)
- **Azure:** de-DE is supported for fast transcription and for custom speech / phrase list. — [Azure language support](https://learn.microsoft.com/azure/ai-services/speech-service/language-support)

### Inferences
- The top open models are within about 0.5 WER points of each other on clean German benchmarks. For this pipeline, what decides the choice is timestamp quality, keyterm support, filler handling and licence, not benchmark WER.
- Scribe v1's 10.8% on the Open ASR Leaderboard contradicts both the Voxtral paper and the vendor's figures. A likely cause is normalization, for example numbers written as digits and an English normalizer applied to German text. Treat it with caution.
- The only fair test is a 10–20 minute in-house German test set built from real VANA recordings, scored on WER and on whether the brand terms are spelled correctly.

### Gaps
- No independent German WER exists for Scribe v2/v3, Deepgram Nova-3 (monolingual de), AssemblyAI Universal-3 Pro, Google Chirp 3 or Azure on the same audio.
- I found no German WER for Whisper large-v3-turbo. The Open ASR German table I read does not list it.
- I could not reach the live Hugging Face Open ASR Leaderboard for the current German ranking.

## Word-timestamp accuracy: WhisperX alignment vs native timestamps, and known Whisper problems and fixes

### Takeaway
Whisper's native timestamps (segment-level, and word-level via cross-attention DTW) are too unreliable for frame-exact cuts. The WhisperX authors say so explicitly, which is why WhisperX adds VAD and wav2vec2 forced alignment. Parakeet/Canary and the commercial APIs return word timestamps natively, but I found no published millisecond error figures for any of them on German. Whisper's known problems include hallucinating in silence, being steered by prompts, and leaving out fillers. These are reduced with VAD, `condition_on_previous_text=False` and careful prompting.

### Cited Findings
- **WhisperX paper:** VAD-based segmentation lets word alignment be constrained to local segments and removes "reliance on Whisper timestamps – which we show to be too unreliable". Words are force-aligned with a phoneme-recognition (wav2vec2) model. The paper reports state of the art on word segmentation benchmarks. — [WhisperX, arXiv 2303.00747](https://arxiv.org/html/2303.00747v2)
- **A secondary article** quotes WhisperX at 93.2% vs Whisper 85.4% word-segmentation precision at a 200 ms tolerance. I could not confirm these figures in the paper text I retrieved. — [Forasoft article](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/whisperx-diarization-word-level-timestamps)
- **WhisperX limitations:** words with characters missing from the alignment model's dictionary get no timing (for example digits and symbols, so "40%" or "KfW-261" can come back without times), and overlapping speech is handled poorly. — [WhisperX PyPI description](https://pypi.org/project/slikts-whisperx)
- **An independent 2024 study** compares WhisperX and MMS with the Montreal Forced Aligner for word alignment. I did not retrieve its numbers. — [arXiv 2406.19363](https://arxiv.org/pdf/2406.19363)
- **faster-whisper:** `word_timestamps=True` gives per-word start and end. Silero VAD is turned on with `vad_filter=True`. By default it removes only silences longer than 2 s, and this can be tuned, for example `min_silence_duration_ms=500`. Batched mode turns VAD on by default. The README sets `condition_on_previous_text=False` in its distil example. MIT licence. — [faster-whisper README](https://github.com/SYSTRAN/faster-whisper)
- **Whisper prompt limit:** only the last 224 tokens of the prompt are used, and earlier tokens are dropped without any warning. Long prompts written in a natural transcript style steer better than short ones. — [OpenAI Whisper prompting guide](https://developers.openai.com/cookbook/examples/whisper_prompting_guide); confusion over the figure (224 vs 244) discussed in [openai/whisper discussion #1824](https://github.com/openai/whisper/discussions/1824)
- **Fillers in Whisper (English study):** Whisper's filler detection rate rose from 0.025 with no prompt to 0.408 with the initial prompt "um, uh". The same prompt also produced a large hallucinated phrase. — [arXiv 2503.06924](https://arxiv.org/pdf/2503.06924)
- **CrisperWhisper:** a Whisper variant with an adjusted tokenizer that makes DTW word timestamps more precise and transcribes verbatim, keeping fillers. Version 1.0 covered English and German. Version 2.0 uses human-labelled English and German evaluation sets. Licence: the weights are CC-BY-NC-4.0 (v1) or the Nyra Health Non-Commercial Research License (v2), so commercial use needs a commercial licence. The code is MIT. — [CrisperWhisper paper](https://arxiv.org/html/2408.16589v1); [HF card v1](https://huggingface.co/nyrahealth/CrisperWhisper); [HF card v2](https://huggingface.co/nyralabs/CrisperWhisper2.0_large); [GitHub](https://github.com/nyrahealth/CrisperWhisper)
- **Parakeet-TDT-0.6B-v3** returns word, segment and character timestamps, with punctuation and capitalization. It handles up to 24 min with full attention, or up to 3 h with local attention. — [HF model card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3)
- **Scribe** returns per-word start and end times, word type and speaker_id. Spaces come back as separate tokens with their own timestamps. Non-speech sounds come back as `audio_event`. — [ElevenLabs STT docs](https://elevenlabs.io/docs/overview/capabilities/speech-to-text)
- **AssemblyAI** returns a `words[]` array with start and end in integer milliseconds and a confidence per word. — [AssemblyAI prompting/keyterms docs](https://www.assemblyai.com/docs/sync-stt/prompting-and-keyterms)
- **Google Chirp 3:** the docs say word-level timestamps "can be optionally enabled, which some transcription degradation is expected". Some language pages list word timestamps as unsupported, which contradicts this. — [Chirp 3 docs](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3)
- **Azure fast transcription** returns segment- and word-level details in `phrases`. — [Azure fast transcription docs](https://learn.microsoft.com/en-au/Azure/ai-services/speech-service/fast-transcription-create)
- **Fillers by vendor:**
  - Deepgram `filler_words` lists only English tokens (uh, um, mhmm), and a Deepgram community answer says the feature works on English audio only. Treat it as unsupported for German. — [Deepgram filler words docs](https://developers.deepgram.com/docs/filler-words); [Deepgram community](https://community.deepgram.com/answers/en/filler-words-deepgram-troubleshooting-1330193886252896321)
  - AssemblyAI-STT-3.7 keeps fillers by default and lists German among its 32 verbatim languages. Universal-3 Pro and Universal-3.5 Pro remove fillers by default. Universal-2 verbatim is English only. — [AssemblyAI filler words docs](https://www.assemblyai.com/docs/pre-recorded-audio/include-filler-words.md)
  - ElevenLabs has a `no_verbatim` switch that removes fillers, false starts and disfluencies, which implies verbatim output with fillers is available. — [ElevenLabs STT docs](https://elevenlabs.io/docs/overview/capabilities/speech-to-text)

### Inferences
- Jump cuts need "äh"/"ähm" both transcribed and timed. Options that do this:
  1. Scribe, verbatim by default and timed per word.
  2. AssemblyAI-STT-3.7, verbatim German.
  3. WhisperX alignment applied to a verbatim transcript. Note that wav2vec2 alignment can only time fillers that appear in the transcript, so Whisper leaving them out also leaves them untimed.
  4. CrisperWhisper, but only with a commercial licence.

  Deepgram cannot do it for German.
- Recommended Whisper settings: `vad_filter=True`, `condition_on_previous_text=False`, a short domain prompt that includes the brand terms and a sample "äh" sentence, then WhisperX/wav2vec2 alignment.
- Whatever engine is used, a final forced-alignment pass over the *corrected* text (after brand-term fixes) gives the most consistent cut points. Regardless of engine, a light snap of word boundaries to the nearest low-energy point is an inexpensive extra safeguard.

### Gaps
- I found no published millisecond timestamp-error figures for German for any engine, including WhisperX, Parakeet, Scribe, Deepgram or AssemblyAI.
- I found no German-specific evidence on how Whisper handles "äh"/"ähm" with or without prompts. The cited study is English.
- I could not verify `hallucination_silence_threshold` (openai-whisper / faster-whisper) from a primary source in this round.

## Custom vocabulary and keyterm support

### Takeaway
Commercial APIs offer explicit keyterm lists that suit KfW, BAFA, GModG and VANA. Scribe batch accepts up to 1000 terms for an extra charge, Deepgram Nova-3 keyterms work for monolingual German and multilingual, AssemblyAI Universal-3 Pro has `keyterms_prompt`, Google offers speech adaptation and Azure offers a phrase list. Whisper only has a 224-token prompt, and Parakeet has no biasing documented on its card, so for open models a deterministic post-correction dictionary is still needed.

### Cited Findings
- **ElevenLabs Scribe:** keyterm prompting works on Scribe v3, v3 Live, v2, v2 Medical (batch) and v2 Realtime. Batch takes up to 1000 keyterms of up to 50 characters each. Realtime takes up to 50 keyterms or 1000 characters per one doc version, and 100 per another. The model uses surrounding audio to decide whether a term fits rather than inserting it blindly. Keyterms cost extra, and an older help page says +20%. — [ElevenLabs keyterm prompting](https://elevenlabs.io/docs/eleven-api/guides/how-to/speech-to-text/batch/keyterm-prompting.md); [Scribe v2 upgrade post](https://elevenlabs.io/blog/scribe-v2-just-got-an-upgrade); [ElevenLabs STT docs](https://elevenlabs.io/docs/overview/capabilities/speech-to-text)
- **Deepgram:**
  - German Nova-3 is enabled with a language parameter. — [Deepgram Sep 2025](https://deepgram.com/learn/deepgram-expands-nova-3-with-german-dutch-swedish-and-danish-support)
  - Multilingual keyterm prompting works with `model=nova-3&language=multi` (Nov 2025). — [changelog 2025-11-26](https://developers.deepgram.com/changelog/2025/11/26)
  - In December 2025 the limit rose to about 500 tokens on a newer multilingual model version, and older versions return Bad Request. — [Deepgram changelog](https://developers.deepgram.com/changelog/speech-to-text-changelog)
  - An older GitHub discussion said keyterms were English-only. Later changelogs supersede it. — [GitHub discussion #1206](https://github.com/orgs/deepgram/discussions/1206)
- **AssemblyAI:**
  - Universal-3 Pro takes `keyterms_prompt`. Sources disagree on the limit, giving 1000 or 200 terms.
  - On async Universal-3 Pro, `prompt` and `keyterms_prompt` cannot be sent in the same request.
  - AssemblyAI has also written about keyterm prompting backfiring.
  - Sources: [AssemblyAI combine keyterms and prompt](https://assemblyai.com/docs/guides/combine-keyterms-and-prompt); [AssemblyAI word boost FAQ](https://www.assemblyai.com/docs/faq/how-can-i-make-certain-words-more-likely-to-be-transcribed.md); [AssemblyAI blog: when keyterm prompting backfires](https://www.assemblyai.com/blog/when-keyterm-prompting-backfires)
- **Google Chirp 3:** speech adaptation (biasing) with phrase or word hints is listed as a feature. — [Chirp 3 docs](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3)
- **Azure:** de-DE custom speech includes a phrase list. For the newer LLM Speech, Microsoft recommends prompting instead of a phrase list. — [Azure language support](https://learn.microsoft.com/azure/ai-services/speech-service/language-support); [Azure LLM Speech](https://learn.microsoft.com/en-au/Azure/ai-services/speech-service/llm-speech)
- **Whisper:** biasing works only through the prompt, of which only the last 224 tokens count. — [OpenAI guide](https://developers.openai.com/cookbook/examples/whisper_prompting_guide)
- **Parakeet-TDT-0.6B-v3:** the card does not mention biasing and warns that words missing from the training vocabulary are unlikely to be recognized. — [HF card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3)

### Inferences
- The six brand terms fit easily within every vendor's limits and also within Whisper's 224 tokens.
- Acronyms such as "KfW", "BAFA" and "GModG" are often written out letter by letter or mis-cased even with keyterms. A post-ASR regex/dictionary pass (for example "K F W" → "KfW", "Bafa" → "BAFA", "Gemodg" → "GModG") followed by a re-alignment step is cheap insurance with any engine.

### Gaps
- I found no published test of keyterm effectiveness on German compound words such as "Tilgungszuschuss" or "Effizienzhaus" for any vendor.
- AssemblyAI's exact keyterm limit for Universal-3 Pro is unclear (1000 vs 200).

## German wav2vec2 alignment models in WhisperX and their licences

### Takeaway
WhisperX's default German alignment model is torchaudio's `VOXPOPULI_ASR_BASE_10K_DE`, not jonatasgrosman's. It is released under **CC BY-NC 4.0 (non-commercial)**, which matters for a company. `jonatasgrosman/wav2vec2-large-xlsr-53-german` is **Apache-2.0** and can be selected with WhisperX's `--align_model` / `model_name` option.

### Cited Findings
- **WhisperX `alignment.py`:** `DEFAULT_ALIGN_MODELS_TORCH` maps `de` to `"VOXPOPULI_ASR_BASE_10K_DE"`. The jonatasgrosman models are the defaults only for ja, zh, nl, pt, ar, ru, pl, hu, fi, fa and el. — [WhisperX alignment.py](https://github.com/m-bain/whisperX/blob/main/whisperx/alignment.py)
- **`VOXPOPULI_ASR_BASE_10K_DE`:** a wav2vec2 base model pretrained on 10k hours of unlabelled VoxPopuli audio in 23 languages and fine-tuned on 282 hours of transcribed German. VoxPopuli's authors released it under CC BY-NC 4.0, and it is redistributed under the same licence. — [torchaudio docs](https://docs.pytorch.org/audio/main/generated/torchaudio.pipelines.VOXPOPULI_ASR_BASE_10K_DE.html)
- **`jonatasgrosman/wav2vec2-large-xlsr-53-german`:**
  - Licence and data: Apache-2.0, fine-tuned from XLSR-53 on Common Voice 6.1 train and validation.
  - Common Voice German test: WER 12.06 / CER 2.92 without LM, 8.74 / 2.28 with LM.
  - Robust Speech Event dev: WER 32.75 without LM.
  - Output is uppercase with no punctuation, and audio must be 16 kHz.
  - Source: [HF model card](https://huggingface.co/jonatasgrosman/wav2vec2-large-xlsr-53-german)
- **WhisperX code** is BSD-2-Clause per the repo. I did not verify this in this round, so treat it as unconfirmed. — [WhisperX repo](https://github.com/m-bain/whisperX)

### Inferences
- For commercial VANA reels, the safer choice is to override WhisperX's German alignment with the Apache-2.0 jonatasgrosman model, or another permissively licensed German CTC model, rather than relying on the CC BY-NC default. Whether alignment-only internal use counts as "commercial use" is a legal question for the company. The cautious reading is that it does.
- The large XLSR-53 model (about 300M parameters) is slower on CPU than the base VoxPopuli model but still workable for short reels. This is an inference, not a measurement.
- CPU feasibility:
  - faster-whisper int8 on CPU runs the *small* model through the README's long benchmark clip in about 1m42s, or 51s batched, on an i7-12700K. — [faster-whisper README](https://github.com/SYSTRAN/faster-whisper)
  - large-v3 on CPU is several times slower; the README gives no figure.
  - Parakeet-v3 needs about 2 GB RAM and is "designed for NVIDIA GPU" systems, though CPU fallback and a GGUF build exist. — [HF card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3)
  - For 30–90 s reels, any of these is feasible on CPU.

### Additional comparison data: cost and data protection
- **Prices**, all list prices from aggregators or vendor blogs, to be verified before budgeting:
  - Scribe v3 about $0.20/h batch. — [AssemblyAI pricing guide, Nov 2026](https://assemblyai.com/blog/speech-to-text-api-pricing)
  - Deepgram Nova-3 batch about $0.0043/min (about $0.26/h). — [Gladia](https://www.gladia.io/blog/cutting-transcription-cost-per-audio-hour-for-meeting-assistants)
  - AssemblyAI Universal-2 about $0.15/h. — [Towards AI, Jul 2026](https://pub.towardsai.net/the-cheapest-speech-to-text-api-can-be-the-most-expensive-03cdf8305316)
  - Google Chirp 3 about $0.016/min standard, or about $0.003/min dynamic batch. — [DevToolLab](https://devtoollab.com/blog/best-speech-to-text-apis)
  - Azure: no figure found, since the public page shows placeholders. — [Azure pricing](https://azure.microsoft.com/en-gb/pricing/details/speech/)
  - Keyterms and silence add cost. Scribe bills every second of audio, including silence. — [ElevenLabs STT docs](https://elevenlabs.io/docs/overview/capabilities/speech-to-text)
- **EU hosting:**
  - ElevenLabs lists EU data residency and zero-retention mode among Scribe v2's enterprise features. Some features, such as speaker names and transcript editing, are not available in residency environments. — [Scribe v2 launch](https://elevenlabs.io/blog/introducing-scribe-v2); [ElevenLabs STT docs](https://elevenlabs.io/docs/overview/capabilities/speech-to-text)
  - Deepgram's EU endpoint `api.eu.deepgram.com` claims in-region processing with "full feature parity", and keyterm updates work there. — [Deepgram German page](https://deepgram.com/learn/german-benchmarks) (per search summary); [Deepgram changelog](https://developers.deepgram.com/changelog/speech-to-text-changelog)
  - AssemblyAI has EU hosts for sync and streaming, with EU streaming moving to Stockholm in March 2026. EU residency for async Universal-3 Pro was not confirmed. — [AssemblyAI sync docs](https://www.assemblyai.com/docs/sync-stt/prompting-and-keyterms)
  - Google Chirp 3 is GA in the `eu` multi-region, with europe-west2/west3 in preview. — [Chirp 3 docs](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3)
  - For Azure, support in Germany West Central for fast transcription was not confirmed.
  - Open models running locally (Whisper, Parakeet, Canary, Voxtral) keep the data on-premise, which the medical benchmark paper points out. — [arXiv 2601.19945](https://arxiv.org/html/2601.19945)
- **Model licences:** Parakeet-TDT-0.6B-v3 is CC-BY-4.0, which allows commercial use with attribution. — [HF card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3)

### Gaps
- I did not verify the Canary-1B-v2 licence or the licences of the Whisper large-v3 / turbo weights in this round. Whisper is widely reported as MIT but was not checked here.
- Azure pricing and the regional availability of fast transcription in Germany could not be confirmed from public pages.
- I found no DPA or GDPR terms analysis for any vendor. Each vendor's DPA and sub-processor list must be reviewed directly.
