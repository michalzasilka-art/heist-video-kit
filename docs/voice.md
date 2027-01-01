# Voice

A film does not need one. If the story needs words, there are three ways.

## 1. Kokoro (free, on your PC, recommended)
Source: https://github.com/hexgrad/kokoro , licence Apache-2.0. Voices: https://huggingface.co/hexgrad/Kokoro-82M (file VOICES.md).

1. Python **3.10 to 3.13** (not 3.14).
2. **espeak-ng** for Windows: https://github.com/espeak-ng/espeak-ng/releases , from the latest release the file ending in `x64.msi`. Mac: `brew install espeak-ng`.
3. `pip install "kokoro>=0.9.4" soundfile` . The first run loads the model (some hundred MB).

```
python tools/voice_kokoro.py films/first/voice.txt voice=am_fenrir speed=1.06
```
It writes `voice/v.wav` and `voice/words.json` (the time of every word) beside your text. `cut.js` and the mixer find them by themselves.

Voices to try: `af_heart` (woman, the best one), `af_bella`, `am_fenrir`, `am_puck` (men), `bm_george`, `bf_emma` (British).

```
# voice.txt
[low voice] The bag is full. [fast] And the street is not empty.
[pause 0.4]
[shouting] RUN!
```
**Honest:** Kokoro cannot really act. A tag like `[whispers]` or `[shouting]` only changes speed, pauses, loudness, pitch and a little the colour of the sound. What helps most: very short sentences, `[pause 0.4]` before the surprise, and strong pictures. Say hard names as they sound ("Strada Ex").

## 2. Piper (free, on your PC, very fast)
Source: https://github.com/OHF-Voice/piper1-gpl , licence GPL-3.0. `pip install piper-tts`. The program is free, **but every voice has its own licence**, some forbid public or paid use. Read the card of the voice before you publish. For public films take Kokoro.

After that you need the times of the words, for Piper as for every other sound file:
```
python tools/voice_words.py voice.wav films/first/voice.txt films/first
```

## 3. ElevenLabs (paid, really acts)
https://elevenlabs.io . Here the tags in brackets are played, not only faster or louder. Use **your own account** and read which plan allows public films. Make the voice on the web page, load it down, turn it into a 16 bit WAV, then `voice_words.py` as above.
**Never write a key into this folder**, not into a script, not into `config.json`, not into the chat.

## Your own voice
The best free actor is you: record in a small room full of cloth, 15 cm from the microphone, then `voice_words.py`.

## Rules
- Do not copy the voice of a real person without a written yes.
- Some platforms want a label for synthetic voices or pictures. The one who publishes decides and sets it.
