# storyloom-rea

Clean-room REA-equivalent εργαλείο αποσύνθεσης βίντεο, γραμμένο από εμάς από την αρχή για το Storyloom. Δεν περιέχει και δεν εκτελεί κώδικα του JuneYaooo/rea-video. Τοπικό μόνο, καμία δικτυακή κλήση.

## Τι βγάζει ανά βίντεο
`breakdown.json`, `VIDEO.md`, `report.html`, `storyboard.jpg`: hard cuts/shots, motion events, easing width estimates, word-sync (με transcript word timestamps), hook breakdown, OCR count/sample (με ocr.json), παλέτα k-means, dark/detail, still runs, loudness LUFS/true-peak/LRA, audio onsets, σιωπές, recipes τεχνικής.

## Χρήση
```bash
python -m storyloom_rea.cli analyze video.mp4 --out out/ --transcript transcript.json --ocr ocr.json
python -m storyloom_rea.cli batch --videos videos/ --meta-dir rea/ --selection selection.json --out outputs/
```
Απαιτεί Python, opencv, numpy, ffmpeg/ffprobe στο PATH.

## Όριο
Ιδιωτική μελέτη τεχνικής. Δεν δημοσιεύεται υλικό τρίτων ως δικό μας.
