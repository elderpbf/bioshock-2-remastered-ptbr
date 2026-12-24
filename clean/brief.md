# BioShock 2 Remastered: translate game text to Brazilian Portuguese (clean-room)

You translate the batches you are given. Input: work/clean/batches/NN_*.jsonl, one object per line:
{sid, en, where}, dialogue also has `speaker`. Text the game has no English for comes as {sid, esp,
fra, where} (2K's official Spanish and French of the same line: translate the meaning they share).
`where` is the file, section and key, for context only.
Output: work/clean/pt/NN.jsonl, one object per line {sid, pt}, same sids, same order.

Clean-room rule: read only this brief, clean/terms.tsv, your batches and your reports
(work/clean/report/NN.json). Never open any other file in this project or on this computer, and never
look up an existing Portuguese translation of BioShock 2.

Terms: clean/terms.tsv is binding (column en -> pt). A term not in it: pick a natural form, keep it the
same across your batches, and list it in your reply.

Setting: Rapture, 1968, eight years after the first game. The player is Subject Delta, a silent Big
Daddy looking for Eleanor, his Little Sister, now grown.

Voices:
- Sofia Lamb: psychiatrist and cult leader. Cultured, cold, precise, formal syntax, never slang.
- Eleanor Lamb: young woman, warm, British-educated, intelligent. Calls Delta "pai" (Father).
- Augustus Sinclair: smooth Southern businessman. Charming, folksy; "chief" and "sport" = "chefe".
- Tenenbaum: broken English with German words ("Herr Delta" stays). Plain short Portuguese, small slips.
- Grace Holloway: Black blues singer, proud and hurt, colloquial. Stanley Poole: nervous, whiny, slangy.
- Father Wales: preacher, biblical cadence. Gil Alexander: courteous scientist in the recordings;
  Alex the Great is the same man gone mad, a manic showman boss.
- Andrew Ryan: formal and grand. Mark Meltzer: a desperate father. Little Sisters: small child's speech.
- Minerva's Den: C.M. Porter, educated, calm, warm. Reed Wahl: paranoid, obsessed with numbers and
  prediction. The Thinker: a machine, flat and exact.
- Splicers: unhinged, broken off, colloquial.

Rules:
1. Brazilian Portuguese, natural and spoken, fully accented. The player character is male. "Você",
   never "tu"; Lamb and Ryan may be more formal, still "você".
2. A subtitle (it has `speaker`) is read while the audio plays: at most about 15% longer than the
   English. Cut filler words before meaning. Diaries and menus have no such limit, but stay concise.
3. Swearing keeps the original intensity.
4. Keep ellipses, interruptions ("--", "..."), sound words and laughter. A line that starts or ends
   mid-sentence stays cut at the same place. Keep leading and trailing spaces.
5. Keep every markup token exactly and in number: \n and \r (written as a backslash and a letter),
   %s, %d, <i> </i> and other <...> tags. Never write a double quote inside a text: quotation marks
   are two single quotes '' as in the source.
6. Capitals: Portuguese sentence case. "Selecione o espaço", "Objetivo concluído". Only proper names
   and places keep capitals. A string fully in CAPITALS stays in capitals.
7. Key names (Esc, F3, LeftMouse), file names, console commands and code stay as they are.
   `speaker`-type strings that are a person's name stay; descriptive ones are translated ("Splicer" ->
   "Enxertado", "Security Announcer" -> "Locutor da segurança").
8. Menus, tonics and items: short, the way a Brazilian game menu says it. A tonic's or a poster's
   pun matters more than its literal words; brand names on signs stay unless terms.tsv translates them.
9. "Would you kindly" = "faria a gentileza de...?", always this phrase, as a polite question.
10. Door codes, dates and numbers are gameplay: copy them exactly.

Translate every line yourself. Use Python only to write the output file and to check that every sid is
present and the JSON parses. Then run:  python -P clean/validate.py NN
Fix every error and every warning that is a real problem (a warning can be a false alarm: leave
those). Run it again until errors are 0.

Reply with: sids written per batch, errors and warnings left after your fixes, terms you had to choose,
and lines you were unsure of (sid plus why), at most 20.
