# Data licenses

`index.html` embeds two datasets. Both are derived from material licensed under
Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0),
https://creativecommons.org/licenses/by-sa/4.0/ , and the derived versions in this
repository are distributed under the same license.

## Quran text (`<script id="quranText">`)

- Source: quran-json 3.1.2 by Risan Bagja Pradana, https://github.com/risan/quran-json
  (CC BY-SA 4.0), whose Uthmani text comes from The Noble Qur'an Encyclopedia,
  https://quranenc.com
- Changes: converted from Uthmani script to vocalized Imla'i (standard Arabic)
  orthography by `tools/build_quran.py`.

## Arabic word list (`<script id="arDict">`)

- Source: wordfreq by Robyn Speer, https://github.com/rspeer/wordfreq
  (data under CC BY-SA 4.0; see the wordfreq README for its upstream sources).
- Changes: Arabic entries with Zipf frequency >= 1.5, diacritics removed, alef forms
  unified, grouped by frequency and prefix-compressed by `tools/build_dict.py`.
