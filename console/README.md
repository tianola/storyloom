# Storyloom console

Μια τοπική σελίδα για το PC. Python μόνο (stdlib), χωρίς npm και χωρίς κλειδιά πληρωμένων υπηρεσιών. Ακούει μόνο στο `127.0.0.1`.

## Εκκίνηση

```
python console/server.py          # ή διπλό κλικ στο console\start.bat
```

Ανοίγει στο http://127.0.0.1:8765/ .

## Τι κάνει

- **Παραγωγή**: λίστα επεισοδίων από το `work/` (long και short), τα 10 στάδια του `make_episode` από το `qc/make-episode.json`, κουμπιά "dry run" και "Τρέξε" (με `--from`, `--force`, `--lang`), ζωντανό log, "Σταμάτα". Τρέχει μία δουλειά τη φορά (κανόνας του repo).
- **Νέο αίτημα**: long-form ή short-form, θέμα, hook, διάρκεια, σημειώσεις. Γράφεται στο `work/requests/<ημερομηνία>-<τύπος>-<όνομα>/brief.json`.
- **Συνομιλία**: μιλάς στο AI τι θέλεις. Όταν η ιδέα κλείσει, προτείνει αίτημα και το αποθηκεύεις με ένα κλικ. Το chat δεν ξεκινά ποτέ δουλειά μόνο του.

## AI backend (δωρεάν)

Σειρά δοκιμής:

1. **OmniRoute** στο `http://localhost:20128/v1` (το ίδιο που χρησιμοποιεί το AI-Shorts-Generator). Ρυθμίσεις από μεταβλητές περιβάλλοντος ή `.env.local`: `OMNIROUTE_BASE_URL`, `OMNIROUTE_API_KEY`, `CONSOLE_MODEL` (προεπιλογή `free/best`).
2. **Ollama** στο `http://localhost:11434/v1`, με το πρώτο εγκατεστημένο μοντέλο ή το `CONSOLE_OLLAMA_MODEL`.

Δεν καλεί Anthropic ή άλλο πληρωμένο API.

## Περιορισμοί

- Τα δωρεάν μοντέλα του OmniRoute έχουν όρια ρυθμού και η ποιότητα αλλάζει ανά μοντέλο. Το Ollama στο RX 580 τρέχει στη CPU, άρα αργά.
- Το αίτημα είναι σημείωση-εντολή, όχι έτοιμο επεισόδιο: από το brief μέχρι `script/` και `storyboard.json` ακολουθείς ακόμα τη ροή του `docs/PRODUCTION-GUIDE.md`.
- Δεν υπάρχει ενιαία εντολή για shorts: τα shorts φτιάχνονται με `work/shorts-vNN/make_vNN.py` στο branch `v15-voice-speed-reverb`. Η κονσόλα τα δείχνει στη λίστα αλλά τρέχει μόνο φακέλους με `make-episode.json` ή `script/`.
- Δεν έχει δοκιμαστεί με πραγματικό OmniRoute: οι δοκιμές χρησιμοποιούν ψεύτικο backend.
