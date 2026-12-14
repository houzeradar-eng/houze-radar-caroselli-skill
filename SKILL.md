---
name: houze-radar-caroselli
description: Crea e modifica i caroselli Instagram di Houze Radar (musica elettronica e club culture), dal brief alle slide finite e controllate. Usala quando si parla di un carosello, di slide o di un post a scorrimento su un DJ, un disco, un festival o un club, anche se la parola «carosello» non compare. Non serve per i reel singoli né per il sito.
---

# Caroselli Houze Radar

Il risultato sono slide 1080 × 1350 già viste e controllate, con la loro caption. Approvare, programmare e pubblicare restano a chi è responsabile del profilo, contenuto per contenuto.

Questa è la versione pubblica: il metodo e gli strumenti, senza le pagine interne della redazione. Regole grafiche, format e piattaforma di pubblicazione sono quelle del tuo progetto: se le hai scritte, leggile prima e, dove dicono cose diverse da questa skill, valgono loro.

Nei comandi, `<skill>` è la cartella di questa skill (quella che contiene questo file).

## Prima di cominciare: leggere

- Le regole grafiche, la lista dei format e il playbook editoriale del progetto.
- `references/tagli.md`: tagli e scalette per format.
- L'ultimo carosello dello stesso format: struttura, tono e caption da cui partire.

Se la bozza esiste già, rileggi la versione corrente prima di toccarla: può essere stata modificata a mano.

## Il brief, prima di tutto

Per ogni carosello **nuovo** il primo passo è un messaggio solo, prima di materiali e grafica. Non serve per le modifiche a una bozza («cambia la slide 3»).

Prima di scriverlo:

- Controlla che non ci sia già una bozza sullo stesso tema.
- Cerca quel tanto che basta perché i titoli che proponi siano veri. Non scaricare niente.
- Se hai i numeri dei caroselli già usciti, guardali per format e per taglio.

Poi chiedi **solo quello che non è già stato scritto**:

1. **Format:** proponine uno e chiedi se va bene.
2. **Taglio:** tre proposte adatte al tema (`references/tagli.md`), ognuna con il titolo di copertina e il motivo per cui qualcuno la condividerebbe o salverebbe. Di' quale sceglieresti.
3. **Reference** (facoltative): un post o un video di cui piace lo stile. Si prende l'idea, non si copia la grafica.
4. **Link o materiali** (facoltativi): articoli, set, foto o video.

Se dai numeri esce qualcosa di utile, aggiungi una riga, sempre con su quanti post si basa. Con meno di 5 post non c'è una regola.

Chiudi con «puoi rispondere in breve, per esempio "1 ok, B", oppure "fai tu"». Se format, taglio e tutto il resto sono già dati, salta il brief. Se un post non si apre, chiedi uno screenshot.

## Il percorso

### 1. Fatti e materiali

- Ogni fatto che finisce su una slide o in caption ha una fonte, salvata prima di usarla; il resto è «non verificato». Date degli eventi solo da siti ufficiali.
- Per i momenti di un artista, cerca per primi quelli legati al Paese del tuo pubblico (per noi l'Italia).
- Le citazioni si usano solo se testuali e con la fonte.
- Copia subito foto e video ricevuti in `<lavoro>/sorgenti/`. Download e allegati spariscono, e servono per riesportare. Prima di scaricare un file chiedi il sì.
- Una slide che parla di un disco ha l'audio di quel disco, dalla versione ufficiale.
- Per ogni foto, video e musica segna origine, autore e permesso in una tabella «Media» (file, slide, da dove viene, di chi è, permesso: sì / no / non verificato). Serve per la consegna e per capire cosa si può pubblicare.

#### Dove cercare foto e video

In quest'ordine, passando al successivo solo se non basta:

1. Il materiale tuo, dell'artista o del partner.
2. I canali ufficiali di artista, etichetta, club e festival: YouTube, Instagram, TikTok.
3. I canali che registrano i set (Cercle, Boiler Room, Club Space, DJ Mag e simili).
4. Le riprese del pubblico: TikTok, Instagram, YouTube. Spesso il momento virale sta solo qui.

Su Instagram e TikTok cerca da profili ufficiali, tag del club o dell'evento, hashtag, suoni usati. Se serve l'accesso, lo fa la persona: non prendere cookie o password dal suo browser. Se un video non si scarica, dalle il link e chiedi il file.

Di ogni video scelto segna il link al post e l'account che l'ha pubblicato: chi ripubblica non è per forza l'autore. Un video non basta come fonte di un fatto, a meno che venga da un profilo ufficiale.

### 2. Scaletta e testi, prima della grafica

Con format e taglio decisi, proponi una tabella: slide, titolo, riga piccola, media, fonte. Sotto, la caption. Aspetta il sì: rifare il testo dopo il montaggio costa un export intero. Salta l'attesa solo se è stato chiesto di consegnare tutto senza passaggi; in quel caso i testi restano segnati «da approvare».

- Testi in inglese. Solo ciò che informa: niente slogan, morali o didascalie aggiunte per riempire.
- La caption non porta crediti di foto, video o musica: le fonti si dicono alla consegna. Le citazioni sulle slide restano firmate. Se un autore o un partner ha chiesto di essere citato, il permesso può dipendere da questo: segnalalo.
- Titoli su due righe, riga piccola su una.
- Al massimo 10 slide: è il limite di Meta per la pubblicazione via API.
- **Prova di viralità**, prima di chiedere il sì. Rispondi in una riga a testa: la copertina ferma lo scorrimento in un secondo? A chi si manderebbe? Perché salvarlo? Cosa si commenta? Se più di una risposta è debole, dillo e proponi un taglio diverso. È un giudizio, non un punteggio: la viralità non si garantisce.
- Nelle line-up nessun DJ più grande degli altri.
- Una sola domanda finale, non due simili di fila.
- Un contenuto pagato va etichettato «Partnership pagata».

#### La caption

Ogni carosello si chiude con una proposta di caption, in inglese.

- **Tagga gli artisti** (`@handle`) che compaiono sulle slide o di cui si sente la musica. L'handle si prende dal profilo ufficiale: non si indovina, un tag sbagliato porta a un'altra persona. Se non lo verifichi, scrivi il nome senza tag e dillo.
- Il tag sta nel testo, non in una riga di credito («video: @…»).
- Se c'è già una caption, parti da quella.

### 3. Scegliere la strada

| Caso | Strada |
|---|---|
| Foto o clip con titolo e riga piccola, da ritoccare a mano | L'editor che usi di solito. |
| Scanner, ritmo, mappe, elenchi animati, o comunque motion | MP4 finito, con Remotion. |

Il montaggio video è in `scripts/montaggio.py`: taglia le riprese, chiama il tuo progetto Remotion, porta a −14 LUFS, codifica per Instagram. In ogni cartella di lavoro bastano `lavoro.json` (formato nell'intestazione dello script) e `sorgenti/`. Il progetto Remotion si indica con la chiave `motion` di `lavoro.json` o con la variabile `HOUZE_MOTION`.

```bash
python3 -I <skill>/scripts/montaggio.py <lavoro>/lavoro.json --provino
```

- `--provino` mostra i ritagli prima di montare. Senza, monta tutto; aggiungendo dei numeri, solo quelle slide.
- Se serve una cosa che il motore non fa, aggiungila lì, così vale anche per i caroselli successivi.

Nei video il DJ sta al centro dell'inquadratura, l'audio c'è dal primo fotogramma, le entrate sono morbide. Il primo fotogramma è la copertina: deve essere già completo e non nero.

### 4. Controllare gli export

```bash
python3 -I <skill>/scripts/controlla.py <cartella-export> --tavola <tavola.jpg>
```

Controlla numero di slide, misure, codec, audio dall'inizio e volume, e compone i primi fotogrammi in una tavola. Poi guarda la tavola e qualche fotogramma a metà di ogni video: lo script non vede testo che copre il soggetto, ritagli sbagliati, DJ fuori centro o refusi. Il tuo giudizio sull'immagine è il controllo che conta.

### 5. Consegna e traccia

Breve, in quest'ordine:

1. dove stanno le slide (o il link alla bozza) e la tavola;
2. **la caption proposta**, pronta da leggere;
3. **le fonti**: per ogni slide da dove vengono i fatti, le foto, i video e la musica, con i link;
4. cosa è da approvare e cosa non è verificato (fatti, diritti, limiti dei materiali).

Salva una scheda del carosello con tabella delle slide, fonti, caption, taglio scelto, dove stanno sorgenti ed export e cosa resta aperto: è il punto di partenza del prossimo.
