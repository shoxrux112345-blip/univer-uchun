# AI tool stack for Uzbek-language science/tech explainer videos (YouTube long-form 7–10 min + Shorts), minimal budget, creator in Uzbekistan — status as of December 2026

Research method note: WebFetch could not reach any of the official hosts (ai.google.dev, elevenlabs.io, aisha.group all failed DNS in this sandbox). All findings below come from WebSearch result pages and snippets. Where a figure could only be found on third-party aggregators (not the vendor's own pricing page), it is flagged "[unverified vs official page]". Several AI pricing pages in late 2026 contradict each other; conflicts are noted explicitly. Exchange-rate conversions (UZS→USD) are my own and assume roughly 12,000–13,000 UZS per USD; that rate is NOT sourced.

## 1. Text-to-speech (TTS) with good Uzbek

### Takeaway
Uzbek TTS is now available from all big vendors except (unconfirmed) OpenAI: Gemini 3.8 Flash / Flash-Lite TTS (officially lists "Northern Uzbek", free tier in AI Studio but with a very small daily request cap), Azure (uz-UZ-MadinaNeural / SardorNeural, 500K free neural characters every month, ~$15/1M after), ElevenLabs Eleven v4 (Uzbek added in v4; v3 did not support it; free plan has no commercial rights), plus cheap local UZS-billed providers (Aisha ~1 UZS/char, Muxlisa 650 UZS/1000 chars, OvozAI, UzbekVoice/MohirAI). No independent Uzbek-specific listening test exists; the creator must A/B test on their own script.

### Cited Findings

**Google Gemini TTS (Gemini API / AI Studio)**
- Google's speech-generation docs list "Northern Uzbek" as supported by both Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`, 130+ languages) and Gemini 3.8 Flash-Lite TTS (`gemini-3.8-flash-lite-tts`, 100+ languages); the model auto-detects the input language — [Gemini API speech generation docs](https://aistudio.google.com/docs/speech-generation); [Firebase AI Logic TTS docs](https://firebase.google.com/docs/ai-logic/generate-speech); [Gemini 3.8 Flash TTS model page](https://ai.google.dev/gemini-api/docs/models/gemini-3.8-flash-tts) (model page could not be fetched; language claim taken from search snippet).
- Pricing [unverified vs official page]: Gemini 3.8 Flash TTS $9.00 per 1M audio output tokens and Flash-Lite TTS $6.00 per 1M, both introductory until 31 Dec 2026 and reportedly doubling on 1 Jan 2027; text input ~$0.50 per 1M tokens — [allmodels.io](https://allmodels.io/audio/models/gemini/gemini-3-8-flash-tts); [aiwiz.uk](https://aiwiz.uk/blog/gemini-3-8-live/).
- Older model pricing for comparison (older info): Gemini 3.1 Flash TTS listed at $1.00/1M input text tokens and $20.00/1M audio output tokens — [metaCTO](https://www.metacto.com/blogs/the-true-cost-of-google-gemini-a-guide-to-api-pricing-and-integration).
- Free tier: one guide says both 3.8 Flash TTS and 3.8 Flash-Lite TTS are "Free of charge" on the Gemini API free tier and usable in Google AI Studio with just a Google account — [Proje Defteri](https://projedefteri.com/en/blog/is-gemini-3-8-tts-free/).
- Free-tier daily cap is tiny and disputed: a Google AI Developers Forum thread reports 3 RPM / 10,000 TPM / 10 requests per day for Gemini 3.8 Flash TTS free tier, strictly enforced since 3 November (2026) — [Google AI Developers Forum](https://discuss.ai.google.dev/t/ai-studio-generate-speech-gemini-tts-11-3/198051); a Japanese developer reports 100 RPD that did not rise even after paying into Tier 1, and fitted 148 narration lines into ~20 requests by batching — [note.com (Ebisuda)](https://note.com/ebibibi/n/nc42becd7e7de?hl=en). Google's official rate-limits page no longer publishes a free-tier TTS daily figure — [DEV Community](https://dev.to/romeroyang/geminis-free-tier-measured-20-requests-a-day-and-google-no-longer-publishes-the-number-4gf2).
- AI Studio "voice design" can generate a custom vocal persona from a natural-language description — [Gemini API voice design docs](https://aistudio.google.com/docs/voice-design).
- Real Uzbek usage evidence: an open-source Uzbek pipeline "script → Gemini TTS → timeline → headless-Chrome frames → ffmpeg" (Reels, films, Flow shorts) uses Gemini TTS speaking Uzbek and documents a quirk: a full-scale noise burst at the end of each clip that has to be trimmed — [xoliddev/ai-video-studio (GitHub)](https://github.com/xoliddev/ai-video-studio).
- General (non-Uzbek, English-leaning) quality ranking: a May 2026 Elo snapshot placed Gemini 3.1 Flash TTS #2 (Elo 1,206), ElevenLabs Eleven v3 #4 (1,178), Azure HD 2.5 #12 (1,123); a vendor-adjacent claim says Gemini 3.8 Flash TTS took first place in Hume AI's Overall Quality Index — reported in search results from [besttts.org compare](https://besttts.org/compare) / [Google vs Azure vs ElevenLabs comparison](https://ttsforfree.com/en/blogs/google-vs-azure-vs-elevenlabs-tts-comparison/) (exact originating page not confirmed; treat as weak evidence, not Uzbek-specific).
- Context: Uzbek was added to the Gemini chatbot in late 2025 (announced with Uzbekistan's Ministry of Digital Technologies) — [Kursiv Uzbekistan, 29 Nov 2025](https://uz.kursiv.media/en/2025-11-29/googles-gemini-chatbot-adds-uzbek-language-support/).

**Google Cloud Text-to-Speech (Cloud TTS, classic + Gemini-TTS)**
- Official Cloud TTS pricing: Chirp 3 HD $0.00003/char ($30 per 1M chars) with a free usage allowance up to 1M chars/month — [Google Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing?hl=en). Standard voices: 4M free chars, then $4/1M — [TextToLab](https://texttolab.com/blog/google-cloud-tts-pricing).
- Billing must be enabled even to use the free tier; free allowances are tracked per voice family — [DEV Community](https://dev.to/just_a_side_project/i-checked-googles-own-billing-console-so-you-dont-have-to-the-real-text-to-speech-free-tier-2l0m).
- Gemini-TTS inside Cloud TTS is GA with 30 voices and "over 70 locales" (75+ on marketing page); no search result confirmed uz-UZ in the Cloud TTS locale table — [Cloud TTS Gemini-TTS docs](https://docs.cloud.google.com/text-to-speech/docs/gemini-tts); [Cloud TTS release notes](https://docs.cloud.google.com/text-to-speech/docs/release-notes?authuser=1); [Cloud TTS product page](https://cloud.google.com/text-to-speech).

**Microsoft Azure AI Speech**
- Official language-support page lists uz-UZ "Uzbek (Latin, Uzbekistan)" — [Microsoft Learn language support](https://learn.microsoft.com/azure/ai-services/speech-service/language-support).
- Voice IDs: uz-UZ-MadinaNeural (female) and uz-UZ-SardorNeural (male) are listed as Latin-script Uzbekistan neural voices — [json2video Madina voice](https://json2video.com/ai-voices/azure/voices/uz-uz-madinaneural/); [json2video Azure Uzbek voices](https://json2video.com/ai-voices/azure/languages/uzbek/) (third-party mirror; not verified on Microsoft's voice gallery).
- Free tier: neural TTS includes 0.5 million characters free per month (F0) — [Azure Speech pricing](https://azure.microsoft.com/en-us/pricing/details/cognitive-services/speech-services/). Paid neural (prebuilt) ≈ $15 per 1M chars (one source says $16) — [TextToLab Azure pricing](https://texttolab.com/blog/azure-text-to-speech-pricing); [Cartesia](https://www.cartesia.ai/learn/top-microsoft-azure-text-to-speech-alternatives). Neural HD listed at $22/1M, reportedly down from $30 in March 2026 — [Litmus Tools review](https://litmustools.com/review/azure-speech/) [unverified vs official page].
- (Older info, Apr 2024) Azure Custom Neural Voice training did not support Uzbek — [Microsoft Q&A](https://learn.microsoft.com/en-us/answers/questions/1652080/request-for-support-in-developing-a-neural-tts-sys).
- Uzbekistan is an eligible country for the Azure free account (billed in USD; $200 credit for 30 days + 12 months of select free services; requires a non-prepaid credit/debit card and phone) — [Azure free account terms](https://azure.microsoft.com/en-us/offers/ms-azr-0044p/).

**ElevenLabs**
- Eleven v4 docs list Uzbek (uz) among its 90+ languages — [ElevenLabs Eleven v4 docs](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4) (snippet only; page not fetchable). An Uzbek developer project notes `eleven_v4` supports Uzbek while v3 does not — [xadjibayev88/Salut (GitHub)](https://github.com/xadjibayev88/Salut) (attribution from search snippet).
- Dubbing conflict: help center lists Uzbek under Dubbing v2 — [ElevenLabs Help](https://help.elevenlabs.io/hc/en-us/articles/48231479965969-Which-languages-are-supported-in-Dubbing-v2); but a 7 Nov 2026 GitHub PR reports the dubbing endpoint returned HTTP 422 "target language 'uz' not supported" — [khusinboev/slaydx PR #135](https://github.com/khusinboev/slaydx/pull/135).
- Plans (Dec 2026): Free $0 (10,000 credits/month ≈ 10 min TTS, NO commercial rights), Starter $6 (30,000 credits, commercial license), Creator $22 (121,000 credits), Pro $99, Scale $299, Business $990 — [gradually.ai](https://www.gradually.ai/en/elevenlabs-pricing/); [CloudZero](https://www.cloudzero.com/blog/elevenlabs-pricing/). First month for $1 promo (until 15 Dec 2026 per aggregators) — [ElevenLabs Uzbek STT page banner](https://elevenlabs.io/speech-to-text/uzbek); [felloai](https://felloai.com/elevenlabs-pricing/).

**OpenAI TTS**
- gpt-4o-mini-tts: $0.60/1M text input tokens, $12.00/1M audio output tokens — [OpenAI model page](https://developers.openai.com/api/docs/models/gpt-4o-mini-tts); ≈ $0.015/min (third-party estimate) — [PromptLayer](https://blog.promptlayer.com/gpt-4o-mini-tts-steerable-low-cost-speech-via-simple-apis/); [Eden AI](https://www.edenai.co/expert-models/openai-gpt-4o-mini-tts). No source found listing Uzbek as supported.

**Local Uzbek providers (billed in UZS)**
- Aisha AI (aisha.group): TTS from 1 UZS per character, STT 425 UZS/min, pay-as-you-go, no monthly fee; free tier via voicelab.uz — [Aisha pricing](https://aisha.group/en/pricing); [Aisha Uzbek TTS](https://aisha.group/en/uzbek-text-to-speech-uz). Aisha also published an open model "Lison Navoiy" (CosyVoice2-based, Apache-2.0) — [aisha-org/navoiy-tts (HF)](https://huggingface.co/aisha-org/navoiy-tts).
- Muxlisa AI (Uzinfocom, state-affiliated): TTS 650 UZS per 1,000 characters, first 4 pages free; 2 Uzbek voices (male/female); STT billed per second with 14 min registration bonus; no contract needed — [Muxlisa.uz](https://muxlisa.uz/en); [Uzinfocom project page](https://uzinfocom.uz/uz/projects/muxlisa-ai-en-3).
- UzbekVoice.ai (MohirAI team): homepage advertises "3 baravar arzon narx" (3× cheaper) but no public rate found; listed as paid with sign-up bonus, TTS voices "Shoira" and "Jasur" — [uzbekvoice.ai](https://uzbekvoice.ai/); [awesome-uzbek-ai list](https://github.com/braindiggeruz/awesome-uzbek-ai).
- OvozAI: Uzbek TTS with 10 min free/month then from 800 UZS/min ("8 voices") — [OvozAI TTS page](https://ovozai.uz/en/uzbek-text-to-speech).
- 2025 news: Aiphoria built Uzbek voice agents tuned to regional accents and mixed Uzbek–Russian speech; actors recorded 100+ hours in three tones — [Kun.uz, 29 May 2025](https://kun.uz/en/news/2025/05/29/ai-starts-speaking-uzbek-dialects-with-human-like-accuracy) (older info; B2B, not a creator tool).

**Open-source Uzbek TTS (zero cost, self-hosted)**
- Meta MMS-TTS Uzbek is Cyrillic-script only and CC-BY-NC 4.0 (non-commercial) — [facebook/mms-tts-uzb-script_cyrillic](https://huggingface.co/facebook/mms-tts-uzb-script_cyrillic).
- F5-TTS Uzbek (Latin, 14.6 h, 2 speakers, experimental, CC BY-NC 4.0) — [mrmuminov/f5-tts-uzbek](https://huggingface.co/mrmuminov/f5-tts-uzbek); Qwen3-TTS 0.6B Uzbek fine-tune with voice cloning, 20 speakers / 32.6 h — [mrmuminov/Qwen3-TTS-12Hz-0.6B-Uzbek](https://huggingface.co/mrmuminov/Qwen3-TTS-12Hz-0.6B-Uzbek); Sayro 1.7B (Qwen3-TTS based) — [uzlm/sayro-tts-1.7B](https://huggingface.co/uzlm/sayro-tts-1.7B); Anadil (VoxCPM2 LoRA, 87,695 utterances single speaker) — [Anadilorg/Anadil_Uzbek_TTS](https://huggingface.co/Anadilorg/Anadil_Uzbek_TTS). None of these cards publish MOS/listening scores.

### Inferences
- Volume estimate (my assumption): a 7–10 min Uzbek narration ≈ 1,100–1,500 words ≈ 9,000–12,000 characters; 4 long videos + 12 Shorts/month ≈ 60,000–80,000 chars. At that volume:
  - Azure F0 (500K free chars/month) covers it entirely at $0 — the most generous "free and commercial-OK" Uzbek option found.
  - Aisha (1 UZS/char) ≈ 60,000–80,000 UZS/month (~$5–7); Muxlisa (650 UZS/1k chars) ≈ 40,000–52,000 UZS (~$3–4). Both bill locally, avoiding foreign-card problems.
  - ElevenLabs Starter (30k credits) is too small; Creator ($22, 121k) fits but is the most expensive option.
  - Gemini 3.8 Flash TTS paid: assuming ~25–32 audio tokens per second (assumption, not verified for TTS output), a 10-min narration ≈ 15,000–19,000 output tokens ≈ $0.14–0.17 at $9/1M (≈ $0.35 after the reported Jan 2027 doubling) — near-free, but needs a billing account (foreign card). Free tier is workable only if many lines are batched per request (10–100 RPD cap).
- Practical choice: Gemini 3.8 Flash TTS (most expressive/steerable; style prompts) and Azure Madina/Sardor (stable, free 500K/mo) are the two primary candidates; local Aisha/Muxlisa are the fallback if foreign payment is impossible. ElevenLabs v4 only if the creator likes its Uzbek voice enough to pay $22/mo.
- Latin vs Cyrillic: Azure's voices and most new open models target Latin script; MMS is Cyrillic only — the script should be written in Latin Uzbek.

### Gaps
- No independent native-listener comparison of Uzbek TTS quality (Gemini vs Azure vs ElevenLabs vs Aisha vs Muxlisa) was found.
- Official Gemini TTS pricing and the Jan 2027 price change could not be verified on ai.google.dev (DNS blocked).
- Whether Google Cloud TTS (classic Chirp 3 HD / WaveNet / Gemini-TTS via Cloud) offers uz-UZ voices: not confirmed by any source.
- OpenAI TTS Uzbek support: no official statement found.
- UzbekVoice.ai/MohirAI per-character TTS price: not published.

## 2. Speech-to-text / subtitles in Uzbek

### Takeaway
YouTube auto-captions officially support Uzbek (long-form and Shorts), so basic subtitles are free. CapCut's built-in auto-captions do NOT appear to support Uzbek (users are requesting it); the workaround is to generate an SRT elsewhere and import it. Since the creator already has the script (TTS input), the most accurate subtitle path is aligning the known script to the audio rather than transcribing. Base Whisper large-v3 is weak in Uzbek without fine-tuning; fine-tunes reach ~25–28% WER on read speech.

### Cited Findings
- YouTube's help page lists Uzbek among automatic-caption languages for long-form videos and Shorts; captions follow the video's default audio language — [YouTube Help: automatic captioning](https://support.google.com/youtube/answer/6373554?hl=en). Kapwing counts 67 auto-caption languages including Uzbek — [Kapwing guide](https://www.kapwing.com/resources/a-complete-guide-to-youtube-subtitles/).
- CapCut: no official list confirms Uzbek for auto-captions; App Store (Uzbekistan storefront) reviews ask CapCut to add Uzbek auto-subtitles — [App Store CapCut reviews (UZ)](https://apps.apple.com/uz/app/capcut-photo-video-editor/id1500855883?see-all=reviews&platform=ipad). CapCut's own pages give inconsistent language counts (~20+, 23, ~30+) — [CapCut help: recognise subtitles](https://www.capcut.com/help/how-to-recognise-subtitles); [CapCut auto-caption tool](https://capcut.com/tools/auto-caption-app). SRT import bypasses the limit — [CapCut help: import subtitles](https://www.capcut.com/help/how-to-import-subtitles).
- Uzbek-specific subtitle service UzCaption outputs SRT usable in CapCut, Premiere, DaVinci, YouTube — [caption.uz](https://caption.uz/en).
- Whisper: un-fine-tuned Whisper large-v3-turbo scored 114.1% WER on 20 FLEURS uz clips while a fine-tuned large-v3 ("BuzzASR/uzbek") scored 25.5% WER / 6.4% CER (repo attribution from search snippet, small sample) — reported in search results alongside [Elshod09K/Uzbek-Whisper](https://github.com/Elshod09K/Uzbek-Whisper) [attribution unverified].
- dataprizma fine-tune of whisper-large-v3-turbo: WER 28.26% on Common Voice 16.1 — [dataprizma/whisper-large-v3-turbo (HF)](https://huggingface.co/dataprizma/whisper-large-v3-turbo).
- On spontaneous Uzbek speech (311 clips), whisper-large-v3-turbo-uzbek: 38.6% WER, 18.5% CER — [rustam1221/uzbek-asr-benchmark-spontaneous (HF)](https://huggingface.co/datasets/rustam1221/uzbek-asr-benchmark-spontaneous).
- Open FLEURS-uz benchmark: GigaAM 7.0% WER on 200 clips; Whisper large-v3-turbo result "pending" — [xakoch/uz-asr-bench](https://github.com/xakoch/uz-asr-bench).
- Gemini 3.5 Transcribe: Google Cloud docs list uz-UZ as "Experimental" — [Google Cloud: Gemini 3.5 Transcribe](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-5-transcribe); OpenRouter lists $2.00/1M input and $12.00/1M output tokens — [OpenRouter](https://openrouter.ai/models/google/gemini-3.5-transcribe-20260827); a blog claims ~$0.005/min (internally inconsistent table) — [eesel.ai](https://eesel.ai/blog/gemini-3-5-transcribe). Word-level timestamps are file-only and "may degrade overall transcription accuracy"; no native SRT export documented — [Gemini API transcription docs](https://ai.google.dev/gemini-api/docs/transcribe).
- Vendor benchmark (marketing): ElevenLabs Scribe v1 15.9% WER vs "Gemini Flash 2" 32.0% WER on FLEURS Uzbek; Scribe rates Uzbek in its "Good" (10–25% WER) tier — [ElevenLabs Uzbek STT](https://elevenlabs.io/nl/speech-to-text/uzbek).
- AssemblyAI supports Uzbek with SRT/VTT export — [AssemblyAI Uzbek](https://www.assemblyai.com/languages/uzbek).
- Local STT prices (competitor-published comparison): per hour — OvozAI 10,000 UZS, Muxlisa 21,000 UZS, UzbekVoice 60,000 UZS; Aisha 425 UZS/min (~25,500 UZS/h) — [OvozAI compare](https://ovozai.uz/en/compare); [Aisha pricing](https://aisha.group/en/pricing). OvozAI's own about page says 1 hour free monthly, then from 8,000 UZS/hour (conflicts with 10,000 on compare page) — [OvozAI about](https://ovozai.uz/en/about).
- Kotib AI (Uzbek STT startup): 50,000+ daily bot users (mostly journalists/content workers); its model scored 72.8% in a bank's Uzbek test — [Daryo, 6 Dec 2026](https://daryo.uz/2026/12/06/bir-yil-oldin-suniy-intellekt-ozbekcha-gapira-olmasdi-prezident-bilan-uchrashgan-kotib-ai-startapi-haqida/); [Spot.uz, Mar 2026](https://www.spot.uz/oz/2026/03/10/kotibai/).

### Inferences
- For TTS-narrated videos the transcript is already known: upload the script as a transcript to YouTube Studio (YouTube auto-syncs timing) or have an LLM/forced-aligner produce SRT; this avoids ASR errors entirely. Burned-in Shorts captions can then be imported to CapCut/DaVinci as SRT.
- If ASR is needed (e.g., recorded human voice), local services (OvozAI, Muxlisa, Aisha, Kotib) or ElevenLabs Scribe are likely more accurate than base Whisper; self-hosted fine-tuned Whisper is free but ~25–40% WER.

### Gaps
- No independent Uzbek WER for Gemini 3.5 Transcribe or YouTube auto-captions.
- Whether CapCut added Uzbek auto-captions by Dec 2026 could not be confirmed either way (needs an in-app check).
- Zero-shot Whisper large-v3 (non-turbo) Uzbek WER on a standard benchmark not found.

## 3. Image generation with a consistent illustration style

### Takeaway
Cheapest high-quality route is Google's Nano Banana family: Nano Banana 3 (launched 8 Dec 2026) at ~$0.034 per 1K image via API (no free API tier) or free-but-rate-limited Nano Banana 2 in the Gemini app / Google Flow daily credits. Midjourney (from $10/mo, no free tier, no API) is the style-consistency leader via Style Reference; Ideogram, Leonardo and Flux offer reference-image consistency at varied price points. Canva's free tier is very limited for AI generation.

### Cited Findings
- Nano Banana 3 (`gemini-nano-banana-3`) launched 8 Dec 2026; API per-image prices match Nano Banana 2.1 at 1K–4K: $0.0336 (1K), $0.0504 (2K), $0.113 (4K), $0.3402 (8K); batch at 50%; reportedly no free API tier — [i10x.ai](https://i10x.ai/news/nano-banana-3-launch-gemini-api-pricing-8k-layers-availability); [OrcaRouter](https://www.orcarouter.ai/blog/nano-banana-3-release-date); [DataStudios](https://www.datastudios.org/post/google-nano-banana-3-layer-editing-api-0-034-per-image) [all secondary, 1-day-old; unverified vs official page].
- Nano Banana Pro is ~$0.134/image; Nano Banana 2.1 halved the 1K price vs Nano Banana 2 ($0.067) and improved multi-turn character consistency — [Shattered](https://shattered.io/nano-banana-2-1-launch-pricing-2026/); [AI Tool Tier](https://aitooltier.com/tools/nano-banana).
- Free consumer access: Gemini app free tier includes Nano Banana 2 with compute-based limits refreshing every ~5 hours up to a weekly cap; Nano Banana Pro not in free Gemini tier but limited Pro access via Google Flow — [TraceAITools](https://traceaitools.com/tools/nano-banana/); [Whizi](https://whizi.io/resources/nano-banana-pro-free/).
- Google AI plans in Uzbekistan: AI Plus $4.99/mo, AI Pro $19.99/mo (same as US), Free $0 — [Gemini subscriptions page, UZ](https://gemini.google/uz/subscriptions/?hl=en). Uzbek students can get Google AI Plus free for a year after SheerID added Uzbekistan (~Oct 2026) — [Yuz.uz](https://yuz.uz/en/news/news-Opm2Ux).
- Midjourney: $10/mo (Basic) to $120/mo (Mega), no free tier, no official public API; Style Reference (--sref) transfers colour/texture/mood; Character Reference for characters — [Layer3 Labs](https://www.layer3labs.io/comparisons/midjourney-alternatives); [NisAI](https://nisai.dev/guides/ai-image-models-compared-2026/).
- Ideogram: Plus ~$20/mo (~$15/mo yearly), Pro $60/mo; free weekly credits; 1–5 tagged reference images and custom models for consistent characters — [Ideogram blog](https://ideogram.ai/blog/best-ai-image-generators-consistent-characters/); [Hokai](https://hokai.io/guides/best-ai-image-generators-2026) (one aggregator lists $7–16; conflicting).
- Leonardo.ai: free 150 tokens/day; paid ~$12–$60/mo; custom trained models and "Elements" for consistent characters — [Techpresso](https://academy.techpresso.co/reviews/is-leonardo-ai-worth-it).
- Flux (Black Forest Labs): usage-based; FLUX.2 [pro] from ~$0.03/megapixel; Kontext ~$0.04–0.08/image; up to 10 reference images; open-weight dev models may be non-commercial — [NisAI](https://nisai.dev/guides/ai-image-models-compared-2026/); [AI Prompts Hub](https://aipromptshub.co/creator/ai-image-generator-cost-for-creators). One 2026 guide: Midjourney edges Flux on style consistency; Flux Kontext strong on character consistency — [NisAI](https://nisai.dev/guides/ai-image-models-compared-2026/).
- Canva Magic Media: free plan limits are small (one source: 50 lifetime image credits + 5 lifetime video credits); Pro pool is reported as either 50 or 500 shared AI credits/month (conflict) — [Fluxnote](https://fluxnote.io/guides/canva-magic-media-limitations); [GPTPrompts](https://gptprompts.ai/ai-pricing/canva-ai-pricing). Canva Pro: $14.99/mo or $119.99/yr (US list); an Uzbek blog quotes $12/mo — [ucards](https://ucards.uk/learn/en/pay-canva-with-crypto); [Salom-AI.uz](https://salom-ai.uz/blog/canva-ai-uzbek/). 10,000+ Uzbek schools get Canva free for 3 years (education grant, not individual Pro) — [Spot.uz, 13 Jul 2026](https://www.spot.uz/oz/2026/07/13/canva-school).

### Inferences
- Cost per video: ~30–40 illustrations at 1K via Nano Banana 3 API ≈ $1.0–1.4; via Gemini app/Flow free quotas ≈ $0 but slower.
- Consistency technique (common across tools): fix a written "style bible" prompt (palette, line style, character sheet), reuse 1–5 reference images per generation (Nano Banana multi-image input, Ideogram references, Flux up to 10 refs, Midjourney --sref code), and edit rather than regenerate (multi-turn editing in Nano Banana/Flux Kontext).
- Text in images: render Uzbek labels in the editor (DaVinci/Remotion/Canva) rather than trusting the model's spelling of Uzbek letters (oʻ, gʻ) — an inference, not tested.

### Gaps
- Official Google pricing page for Nano Banana 3 could not be fetched; whether Nano Banana 3 improves character consistency is unconfirmed.
- Exact Gemini-app free image quota (numbers) not published.
- Midjourney/Ideogram/Leonardo current official prices not verified on vendor pages.

## 4. AI video generation for B-roll

### Takeaway
Sora is gone (app shut 26 Apr 2026, API 24 Sep 2026). For a minimal budget, the best options are Google Flow's 50 free daily credits (≈5 Veo 3.1 Lite clips/day) and Veo 3.1 Lite/Fast via API ($0.05–0.12/s), with Hailuo (~$0.06/s) and Kling as cheap alternatives. Crucially, the free tiers of Kling, Hailuo, Dreamina/Seedance and Runway are watermarked and/or non-commercial — and a monetized YouTube channel is commercial use — so free credits are only safe for tests unless terms say otherwise.

### Cited Findings
- Sora web/app discontinued 26 Apr 2026; Sora API discontinued 24 Sep 2026 — [OpenAI Help Center](https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation).
- Veo 3.1 on Gemini API: Standard $0.40/s (720p/1080p), $0.60/s (4K); Fast $0.10/$0.12/$0.30; Lite $0.05 (720p)/$0.08 (1080p), no 4K; audio included; no free API tier; Veo 3 retired 30 Jun 2026 — [BenchLM](https://benchlm.ai/media-pricing/veo); [8frame](https://www.8frame.co/blog/veo-3-1-price-comparison-2026); [Magic Hour](https://magichour.ai/blog/veo-3-pricing) [unverified vs official page; one outlier vendor page claims $0.75/s].
- Google reportedly positions "Gemini Omni Flash" as default video model at ~$0.10 per effective 720p second, with Veo 3.1 kept for native audio, 4K, first/last frame and scene extension — reported in search results from [BenchLM](https://benchlm.ai/media-pricing/veo) / [CloudZero](https://www.cloudzero.com/blog/veo-3-pricing/) [unverified].
- Google Flow: 50 free credits/day (no rollover); Veo 3.1 Lite 720p = 10 credits/clip (≈5 clips/day); Google AI Pro adds 1,000 monthly Flow credits; Veo 3.1 Fast/Quality reportedly retire from Flow after 5 Dec 2026 while Lite stays — [Fello AI](https://felloai.com/google-flow/); [WaveSpeed](https://wavespeed.ai/blog/cost-and-billing/google-flow-pricing-2026/); [CostGoat](https://costgoat.com/pricing/google-flow); [Aliteq](https://aliteq.com/is-veo-3-free).
- Kling: free accounts get 66 credits/day (no rollover), watermark, 720p, personal/non-commercial use; paid tiers of 660 / 3,000 / 18,000 / 57,000 credits; official page lists "commercial use" as a paid benefit; entry price reported ~$6.99–$10/mo (conflicting) — [Kling membership page](https://kling.ai/app/membership/membership-plan); [Aireiter](https://aireiter.com/blog/kling-ai-free-tier-2026); [eesel](https://www.eesel.ai/blog/kling-ai-pricing). Per-second cost estimates range $0.10–0.48 (one outlier $0.029) — [DevTk.AI](https://devtk.ai/en/blog/ai-video-generation-pricing-2026/); [ApiFrame](https://apiframe.ai/blog/ai-video-api-pricing-2026).
- Hailuo (MiniMax): ~$0.059/s at 768p on entry plan (Dec 2026 check); Hailuo 2.3 Fast ~$0.066/s; Standard $14.99/mo list; free trial credits are watermarked and non-commercial; paid-plan terms: "We do not claim ownership over content you generate…while on a paid subscription plan" — [ToolIndex](https://toolindex.net/blog/ai-video-generators-price-per-second-2026); [ReelMind](https://reelmind.ai/blogs/hailuo-commercial-use-and-licensing-explained); [Troiana](https://troiana.net/guides/hailuo/). MiniMax H3 (Hailuo 3.0) is described as open-weight — [HF blog](https://huggingface.co/blog/ResterChed/minimax-h3-hailuo-3-0).
- Seedance (ByteDance, via Dreamina/CapCut): CapCut lists Seedance 2.5 from $0.12/s; Dreamina free 120 credits/day (US) with watermark, but a 6 Dec 2026 source says Seedance 2.0/2.5 are now subscriber-only on Dreamina; Dreamina ToS (Jan 2026) bars commercial use of free content — [Aliteq](https://aliteq.com/is-seedance-free); [Hokai](https://hokai.io/guides/seedance-2-free-where-to-use-2026); [AI Media Studio](https://www.ai-media-studio.com/dreamina-pricing).
- Runway: Free = 125 one-time credits, watermarked; Standard $15/mo (625 credits); Gen-4.5 = 12 credits/s, 2–10 s clips, Standard plan or above; API $0.01/credit (≈$0.12/s) — [Runway Help: Free plan](https://help.runwayml.com/hc/en-us/articles/50404627334547-Free-plan-details); [Runway API pricing](https://runway.com/pricing?tab=api); [Magic Hour](https://magichour.ai/blog/runway-gen-45-pricing). Commercial rights on Standard: conflicting sources — [eesel](https://eesel.ai/blog/runway-ai-pricing).
- Canva AI video: free = 5 lifetime video credits (≤4 s, silent, older model); Pro unlocks Veo 3 8-second clips with audio — [Fluxnote](https://fluxnote.io/guides/canva-magic-media-limitations); [Morphed](https://morphed.app/blog/canva-ai-video-generator-pricing); [Amrytt](https://amrytt.com/canva-ai-video-review/).

### Inferences
- Budget math (from rates above): one 8-s B-roll clip ≈ $0.40 (Veo 3.1 Lite 720p), $0.96 (Veo Fast 1080p), $3.20 (Veo Standard 1080p), ~$0.47 (Hailuo 768p). Ten clips per long video ≈ $4–10 at Lite/Fast tiers. Shorts can reuse the same clips.
- For science content, public-domain NASA/ESA footage + AI illustrations animated with Ken Burns/Remotion motion are cheaper than AI video; reserve AI video for concepts with no real footage (e.g., molecules, historical scenes).
- Native audio from Veo is irrelevant here (narration is TTS); turning audio off is not possible on Gemini API Veo per the sources, so audio is paid for regardless.

### Gaps
- Official per-second prices for Veo/Omni, Kling, Seedance not verified on vendor pages (DNS/fetch blocked).
- Max clip length per model (beyond Runway 2–10 s and Veo/Canva 8 s) not confirmed.
- Whether Google Flow's free daily credits carry commercial-use rights — not found.

## 5. Editing / assembly and stock footage licensing

### Takeaway
DaVinci Resolve (free, no watermark, UHD/60fps) is the safest full editor; CapCut is usable but has no confirmed Uzbek auto-captions and its sister app TikTok is blocked in Uzbekistan (CapCut's own status there is unconfirmed). A fully programmatic, free pipeline (Gemini TTS → ffmpeg/Remotion) already exists for Uzbek. For science footage, NASA imagery is generally public domain (with logo/person exceptions) and ESA material is reusable commercially only when marked CC BY-SA 3.0 IGO; Pexels/Pixabay allow free commercial use without attribution.

### Cited Findings
- DaVinci Resolve 21: free version $0, no time limit, no watermark, up to UHD 3840×2160 at 60fps, 8-bit; Studio $295 one-time adds 10-bit, advanced AI tools, some GPU effects (noise reduction, lens blur) — [Capterra](https://www.capterra.com/p/209733/DaVinci-Resolve/pricing/); [CostBench](https://costbench.com/software/video-editing/davinci-resolve/free-plan); [Toolradar](https://toolradar.com/tools/davinci-resolve/pricing.md); [TechRadar review](https://techradar.com/pro/software-services/davinci-resolve-21-2026-video-editing-software-review).
- Remotion: free license for individuals and organizations up to 3 people (same features as Company License); Company License $25/seat/month; Remotion 5.0 license may change — [Remotion license docs](https://www.remotion.dev/docs/license); [Remotion license FAQ](https://www.remotion.dev/docs/license-pricing-compliance/faq); [Remotion terms](https://www.remotion.dev/docs/terms).
- Uzbek-specific programmatic pipeline (script → Gemini TTS → timeline → headless-Chrome frames → ffmpeg) exists as open source — [xoliddev/ai-video-studio](https://github.com/xoliddev/ai-video-studio).
- TikTok has been inaccessible in Uzbekistan since July 2021 under the personal-data law; VPN use is legal but VPN sites have been blocked at carrier level — [Nomadwise](https://www.nomadwise.io/blog/best-vpn-uzbekistan); [Wikipedia: Censorship of TikTok](https://en.wikipedia.org/wiki/Censorship_of_TikTok). CapCut appears in the Uzbekistan App Store storefront with Uzbek reviewers — [App Store UZ](https://apps.apple.com/uz/app/capcut-photo-video-editor/id1500855883?see-all=reviews&platform=ipad). Uzbek-tagged CapCut templates exist — [CapCut template "Uzbek"](https://www.capcut.com/template-detail/Uzbek/7541287718949621053).
- NASA: content generally not copyrighted in the US; free for educational/informational use without explicit permission; NASA insignia/logotype are NOT public domain; endorsement/promotional use of NASA identifiers prohibited; identifiable persons may need consent for commercial use — [NASA images & media guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/). Third-party images hosted by NASA (and some joint foreign-agency images) may be copyrighted — [Wikilegal/NASA images](https://meta.wikimedia.org/wiki/Wikilegal/NASA_images). JPL has its own image-use policy — [JPL Image Use Policy](https://jpl.nasa.gov/jpl-image-use-policy).
- ESA: images/videos released under CC BY-SA 3.0 IGO may be reproduced and adapted without further permission if credited with license link; other ESA website content may not be used commercially without written authorisation — [ESA Copyright Notice Images](https://www.esa.int/ESA_Multimedia/Copyright_Notice_Images); [ESA Terms and Conditions](https://www.esa.int/ESA_Multimedia/Terms_and_Conditions); [ESA CC conditions & FAQ](https://open.esa.int/image-usage-creative-commons/embed).
- Pexels: free for personal and commercial use, attribution optional; extra consent may be needed for identifiable people/brands in promotional use — [Pexels Help](https://help.pexels.com/hc/en-us/articles/360042295174); [Pexels Terms](https://pexels.com/terms-of-service). Pixabay: free commercial/non-commercial use, no attribution required; no standalone resale; people/logos/brands may need third-party consent — [Pixabay License](https://pixabay.com/en/service/license/).
- YouTube CC-BY: reusing others' CC BY content requires attribution; videos with Content ID claims can't be marked CC BY — [YouTube Help: license types](https://support.google.com/youtube/answer/2797468?hl=en).

### Inferences
- Lowest-cost stack: DaVinci Resolve free (long-form) + CapCut or DaVinci vertical timeline (Shorts), subtitles imported as SRT; or an ffmpeg/Remotion pipeline (free for a solo creator) to template recurring formats.
- Science visuals: NASA (incl. Hubble/JWST NASA releases) and ESA CC BY-SA 3.0 IGO images are strong free sources; keep a credits list in the description (needed for ESA CC; courteous for NASA). Note CC BY-SA "share-alike" may apply to adaptations of ESA imagery.
- Monetized YouTube = commercial use: avoid free-tier AI outputs whose ToS are non-commercial (Kling free, Dreamina free, Hailuo free, ElevenLabs free).

### Gaps
- Whether CapCut is blocked or restricted in Uzbekistan in 2026 (as TikTok is) — no source found; whether CapCut Pro can be purchased from Uzbekistan — no source found.
- ESA/Webb (esawebb.org) and ESA/Hubble (esahubble.org) specific CC BY 4.0 terms not checked.

## 6. Payment availability from Uzbekistan

### Takeaway
Domestic Humo/Uzcard cards do not work on foreign AI services; Visa/Mastercard cards from Uzbek banks may work, but it depends on the bank and on enabling international online payments. Google AI Pro is officially sold in Uzbekistan at $19.99/mo, Azure accepts Uzbekistan for the free account (USD billing), and local Uzbek TTS/STT providers bill in UZS — the most reliable payment route for narration.

### Cited Findings
- Humo and Uzcard are domestic systems that foreign checkouts don't accept — [Sirapays](https://www.sirapays.com/blog/chatgpt-payment-failed-uzbekistan-2026).
- Whether an Uzbek-bank Visa/Mastercard works "depends on the bank and on whether international online payments are enabled"; advice: call the bank, test with a one-month plan; OpenAI asks to turn VPN off during payment; app-store purchases via Apple ("most credit and debit cards" for Uzbekistan) or Google Play are a fallback — [MARS IT School](https://marsit.uz/en/blog/chatgpt-claude-uzbekistan).
- Most AI image/video/audio tools (Midjourney, Runway, ElevenLabs, Suno, etc.) bill through Stripe and generally accept ordinary Visa/Mastercard — [PinkCard guide](https://pinkcard.cc/en/guides/virtual-card-for-ai-image-video-audio-tools/) (vendor of virtual cards; marketing source; no Uzbek-specific confirmation).
- Google AI subscriptions listed on Google's Uzbekistan page: Free $0, AI Plus $4.99, AI Pro $19.99 (USD) — [Gemini subscriptions UZ](https://gemini.google/uz/subscriptions/?hl=en).
- Azure free account: Uzbekistan eligible, billed in USD; prepaid/gift cards not accepted — [Azure free account terms](https://azure.microsoft.com/en-us/offers/ms-azr-0044p/); [Azure supported payment methods](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/supported-payment-methods). An Uzbek user asked on Microsoft Q&A how much money a Mastercard needs to register (shows Uzbek cards are used for Azure sign-up attempts) — [Microsoft Q&A](https://learn.microsoft.com/answers/questions/1021983/how-much-money-my-mastercard-needed-to-registrate.html?orderby=newest).
- Canva accepts Visa/Mastercard and charges in USD if local currency is unsupported — [Canva Help](https://www.canva.com/help/pay-credit-debit-card/); local-bank cards can still be declined — [EverTry](https://evertry.co/blog/does-canva-accept-visa-and-mastercard/).
- Local providers price in UZS (Aisha pay-as-you-go; Muxlisa per-character/per-second; OvozAI per minute/hour) — [Aisha pricing](https://aisha.group/en/pricing); [Muxlisa.uz](https://muxlisa.uz/en); [OvozAI](https://ovozai.uz/en/uzbek-text-to-speech).

### Inferences
- Recommended order: (1) get a USD Visa/Mastercard (ideally a virtual "international" card) from an Uzbek bank with e-commerce abroad enabled; (2) use it for Google (AI Pro or Gemini API billing) — the single subscription that covers Nano Banana, Flow/Veo credits and TTS; (3) for narration with zero foreign-payment risk, use Azure F0 free tier (still needs a card for sign-up) or local UZS-billed Aisha/Muxlisa.
- Free-only stack is feasible: Gemini AI Studio TTS (batched) or Azure F0 for voice + YouTube auto-captions/script upload + Gemini app/Flow free image/video credits + NASA/ESA/Pexels footage + DaVinci Resolve free. Paid upgrades with best value: Google AI Pro ($19.99) or Gemini API pay-as-you-go (a few dollars per video).

### Gaps
- No source confirmed per-vendor acceptance of Uzbek-issued Visa/Mastercard for Midjourney, ElevenLabs, Kling, Runway, Hailuo or CapCut Pro.
- Whether local providers accept Click/Payme/Uzcard/Humo was not confirmed in search snippets.
- Local-currency (UZS) or tax-inclusive price of Google AI Pro in Uzbekistan not found.
