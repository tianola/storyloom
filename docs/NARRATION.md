# Πώς γράφεται η αφήγηση

Στις 2026-12-24 ο Θανάσης απέρριψε και τα δύο κείμενα (long και short): «είναι εντελώς AI κείμενο, δεν είναι
natural και φυσικό». Αυτό το αρχείο λέει τι έφταιγε και πώς γράφουμε από εδώ και πέρα. Ο έλεγχος είναι στο
`storyloom/spoken.py`· τρέχει στο `tools/make_short.py` και στο `tools/qc_script.py`.

## Ο κανόνας

Το έμαθες πριν από μία ώρα και το λες σε έναν φίλο στο ίδιο τραπέζι. Διάβασε κάθε γραμμή δυνατά. Αν δεν θα
την έλεγες έτσι, γράψ' την ξανά.

## Πριν και μετά

| Απορρίφθηκε | Γράφουμε |
|---|---|
| Ottawa. December second. One government system. About one hundred twenty-five thousand documents affected. | At the start of December, Canada admitted that somebody had been inside a government system and got to about a hundred and twenty-five thousand documents. |
| That single sentence contains a breach, a number and a mystery. | (σβήνεται, δεν λέει τίποτα) |
| Here is the promise: we will separate three things. | (σβήνεται, ξεκίνα την ιστορία) |
| But rewind: in late November, Canada's chief information officer announced unauthorized activity. | It starts at the end of November, with a statement that doesn't say much. |
| Every word in that sentence carries weight, especially the word appeared. | They said it "appeared" to be AI tools, so they weren't sure either. |
| Your photos are not in a cloud. A rack of machines writes them down. | Some of your photos might be sitting in an old paper mill in Finland. |

## Τι κάνουμε

- **Contractions.** it's, that's, they're, don't. Μετρημένα ανά 100 λέξεις: AI FOR SAVAGES 3,6, fern 1,4, τα δύο
  κείμενα που απορρίφθηκαν 0,0.
- **Ενωμένες σκέψεις.** `so`, `and`, `but`, `because`, `which`. Μακριές προτάσεις μαζί με κοντές.
- **Καθημερινές λέξεις.** «bought the whole place», «some guy walking around».
- **Ένα πράγμα που φαίνεται** σε κάθε γραμμή: αντικείμενο, τόπος, άνθρωπος που κάνει κάτι.
- **Hook = το πιο παράξενο αληθινό γεγονός**, ειπωμένο απλά. Η περιέργεια βγαίνει από το γεγονός.
- **Στα 30 δευτερόλεπτα** ο θεατής ξέρει τι θα μάθει, επειδή το έδειξε η ιστορία. Δεν το ανακοινώνουμε.

## Τι δεν γράφουμε

- Ανακοινώσεις: here is the promise, by the end, the real question is, let's dive in.
- Εισαγωγή με άνω και κάτω τελεία: «But rewind:», «The wording was precise:».
- Γκρέμισμα ισχυρισμού που δεν έκανε κανείς: «It's not a cloud. It's a building.»
- Τρεις ή περισσότερες προτάσεις των 1–3 λέξεων στη σειρά.
- Πρόταση που σχολιάζει την προηγούμενη («that sentence carries weight»).

Τα όρια είναι στο `workflow/style.json` (`script.spoken`) και οι φράσεις στο `workflow/language.json`
(`stock_phrases`). Ο έλεγχος πιάνει τα παραπάνω, όχι ένα βαρετό κείμενο. Αυτό το κρίνει το αυτί.
Επεισόδιο που έχει ήδη φωνή παίρνει μόνο προειδοποιήσεις.
