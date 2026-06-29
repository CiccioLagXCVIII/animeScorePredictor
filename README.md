# 📺 Metadati Produttivi e Prevedibilità del Successo: Anime Score Predictor

Questo progetto propone uno studio empirico e comparativo per la previsione del punteggio medio (`score`) delle opere d'animazione sulla piattaforma MyAnimeList (MAL) basandosi esclusivamente su **informazioni disponibili in fase di pre-produzione**. 

A differenza dei tradizionali sistemi di raccomandazione o di analisi del sentiment post-rilascio, questo lavoro si configura come uno strumento di **stima predittiva a priori**. L'obiettivo è determinare se, e in quale misura, la combinazione di vincoli tecnici, budgetari impliciti e scelte strutturali possa spiegare il gradimento finale del pubblico, supportando produttori e investitori nella valutazione preliminare dei titoli.

---

## 🔬 La Sfida Accademica: Rigorosa Prevenzione del Data Leakage

La principale sfida metodologica del progetto risiede nella rigorosa esclusione di qualsiasi forma di **Data Leakage**. Per simulare uno scenario reale di pre-produzione, il dataset è stato depurato da qualsiasi metrica legata al feedback degli utenti o alla popolarità post-messa in onda.

### Variabili Escluse (Data Leakage):
*   **Metriche di popolarità accumulata:** `members`, `favorites` (accumulati nel corso degli anni).
*   **Indici di popolarità e ranking:** `rank`, `popularity`.
*   **Volumi di feedback diretto:** `scored_by` (fortemente correlato al voto medio finale).
*   **Stato di trasmissione:** `airing` (ridondante rispetto alla variabile temporale).

### Predittori Utilizzati (Pre-Release Metadata):
*   **Fattori Intrinseci e di Produzione:** Studio di animazione principale, Fonte dell'opera (Manga, Novel, Originale, ecc.), Generi dominanti, Rating di censura, Formato (TV, Movie, OVA, ONA, Special).
*   **Componenti Temporali:** Anno e stagione di debutto.
*   **Vincoli di Struttura e Budget:** Numero totale di episodi, durata stimata in secondi (`durationSeconds`), e presenza/numero di sigle (`openingCount`, `endingCount`) come proxy dell'investimento economico.

---

## 🛠️ Stack Tecnologico e Ambiente di Esecuzione
*   **Linguaggio:** Python 3.12+ 
*   **Data Science & Engineering:** Pandas, NumPy, SciPy
*   **Data Visualization:** Matplotlib, Seaborn
*   **Machine Learning Classico:** Scikit-Learn
*   **Deep Learning:** TensorFlow 2.21.0 / Keras
*   **Ottimizzazione Hardware:** Configurazione ottimizzata per architettura **NVIDIA Blackwell (Compute Capability 12.0 / RTX 5060 Laptop GPU)** con accelerazione CUDA e compilazione JIT (*Just-In-Time*) per l'addestramento accelerato di reti neurali.

---

## 📊 Pipeline I: Data Ingestion & Imputation (`animeDatasetCleaner.ipynb`)

La fase di pulizia ha elaborato un dataset grezzo di **14.474 record**, strutturando una pipeline di recupero e standardizzazione che ha ridotto il rumore statistico mantenendo l'integrità informativa.

```
[Dataset Grezzo] ➔ [Rimozione Leakage & NaN target] ➔ [Sostituzione Valori Mancanti Tramite API] ➔ [Feature Engineering] ➔ [Dataset Pulito]
```

### 1. Trattamento del Target e Filtraggio Iniziale
*   **Pulizia del Target:** Rimozione rigorosa dei record privi di valutazione reale o con valore nullo (`score = 0` o `NaN`), isolando i campioni utili per l'apprendimento supervisionato .
*   **Drop dei Metadati Irrilevanti:** Eliminazione di dati di testo non strutturati o ridondanti (`title`, `image_url`, `licensor`, `background`).

### 2. Strategie di Data Imputation
*   **Imputazione tramite API Esterne:** Per i valori mancanti o indicati come "Unknown" su colonne chiave come `type`, `startAiring`, `finishAiring`, `rating` e `episodes`, è stata implementata una pipeline di recupero dati mediante richieste mirate alle API ufficiali di MyAnimeList.
*   **Imputazione Statistica Robusta:** Nei restanti casi residuali di valori mancanti (come le durate o gli episodi per serie in corso), si è proceduto all'imputazione mediante la **mediana condizionata per tipologia di opera** (es. mediana della durata per i soli *Movies* o per le serie *TV*), minimizzando la sensibilità agli outlier.

### 3. Feature Engineering Strategico
*   **Estrazione Temporale:** Scomposizione di `startAiring` in `premieredYear` e `premieredSeason` , affiancata dal calcolo dell'età dell'opera (`animeAge` in giorni rispetto all'ultimo record storico) per catturare l'evoluzione tecnologica e i trend generazionali dei consumatori .
*   **Parsing delle Durate:** Trasformazione delle stringhe temporali eterogenee nella misura continua espressa in secondi (`durationSeconds`) .
*   **Proxy di Budget e Struttura:** Conteggio esatto delle sigle iniziali (`openingCount`) e finali (`endingCount`) estratti dai metadati testuali .
*   **Sintesi delle Relazioni (`related`):** Mappatura della complessità della rete di relazioni (es. se l'opera ha un prequel o appartiene a un franchise esistente) traducendola in metriche binarie e continue (`isSequel`, `isAlternative`, `isFullStory`, `relatedNumber`, `isAdaptation`) .

---

## 📈 Pipeline II: Data Preprocessing & Modeling (`animeDatasetPredictor.ipynb`)

Prima dell'addestramento, i dati puliti (pari a **12.515 record** finali)  sono stati preparati per i singoli modelli, prestando attenzione alle diverse esigenze geometriche degli algoritmi utilizzati.

### 1. Codifica avanzata delle variabili categoriali
*   **One-Hot Encoding Controllato:** Applicato alle variabili nominali a bassa cardinalità (formato, sorgente, ecc.) . Per prevenire la multicollinearità (la cosiddetta *dummy variable trap*), sono state rimosse manualmente le colonne di riferimento associate alle risposte nulle o "Unknown" .
*   **Ordinal Encoding:** Utilizzato per la colonna `studioSize`, mappando i valori testuali in una scala numerica coerente con l'ordine dimensionale degli studi di produzione (da *indie* a *major*) .
*   **Target Encoding con Smoothing ($m=10$):** Applicato alla feature ad alta cardinalità `mainProducer` (32 categorie) . L'applicazione della formula di smoothing previene l'overfitting per i produttori rappresentati da una sola opera, bilanciando la media locale del produttore con la media globale del dataset .

### 2. Trasformazioni Geometriche e Riduzione dell'Asimmetria
*   **Correzione dello Skewness:** Variabili numeriche con distribuzioni fortemente asimmetriche e a coda lunga (`episodes`, `openingCount`, `endingCount`) sono state stabilizzate applicando la trasformazione logaritmica $\log(1+x)$ .
*   **Scaling:** Applicazione dello `StandardScaler` esclusivamente sulle partizioni di addestramento per garantire che variabili a scala ampia (es. `durationSeconds`) non dominino i gradienti rispetto a metriche minori .

---

## 🤖 Fase di Training e Analisi Comparativa dei Modelli

La fase di modellazione ha testato quattro paradigmi differenti, ottimizzati mediante una strategia di validazione rigorosa: **Split 80/20** (con un ulteriore 10% estratto dal train come validation set per l'early stopping della rete neurale) e **5-Fold Cross-Validation** per i modelli classici .

La metrica di valutazione primaria è il **Mean Absolute Error (MAE)**.

| Modello / Algoritmo                        | Iperparametri Ottimizzati                                                                                                   | MAE (Train) |   MAE (Test)    | Considerazioni Accademiche / Note di Addestramento                                                                                                                                                                                                                        |
| :----------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------- | :---------: | :-------------: | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Ridge Regression** *(Baseline)*          | `alpha = 10`                                                                                                            | 0.5496  | **0.5434**  | Fornisce la baseline di linearità. L'analisi dei residui evidenzia un comportamento "prudente": il modello tende a convergere verso la media globale, sottostimando i punteggi eccellenti (>8) e sovrastimando quelli gravemente insufficienti (<4) .                 |
| **Random Forest Regressor**                | `n_estimators = 800`<br>`max_depth = 20`<br>`min_samples_split = 13`<br>`min_samples_leaf = 4`<br>`max_features = 0.4`  | 0.3692  | **0.4956**  | Cattura efficacemente le interazioni non lineari tra le feature categoriali (es. Studio $\times$ Genere). Mostra una moderata tendenza all'overfitting, controllata limitando la profondità e aumentando i campioni minimi per foglia.                       |
| **Support Vector Regression (SVR)**        | `kernel = rbf`<br>`C = 1.2`<br>`epsilon = 0.15`<br>`gamma = 'scale'`                                                    | 0.3734  | **0.4710**  | **Miglior Modello Classico.** La proiezione dello spazio delle feature tramite kernel RBF si adatta perfettamente alla natura complessa e multi-dimensionale del dataset, garantendo la migliore capacità di generalizzazione sul test set.                  |
| **Neural Network (Multilayer Perceptron)** | `activation = leaky_relu`<br>`dropout = 0.25`<br>`huber_delta = 0.5`<br>`learning_rate = 0.01`                      | 0.4369  | **0.4813**  | Architettura a due strati nascosti (128-64) con regolarizzazione Dropout e Batch Normalization . Ottimizzata tramite **Keras Tuner** . L'addestramento con **Huber Loss** mitiga l'impatto degli outlier estremi (es. opere con durata anomala). |

---

## 📈 Analisi dei Residui e Limiti Predittivi

L'analisi dei residui (eseguita graficamente nel progetto) evidenzia che l'errore medio si concentra attorno allo zero con una distribuzione quasi gaussiana, a conferma della mancanza di bias sistematici nei modelli . 

Tuttavia, emerge una barriera predittiva intrinseca: **la natura artistica dell'opera**. Poiché il dataset analizza esclusivamente metadati tecnici preliminari (es. la durata o il giorno di trasmissione), dettagli qualitativi non strutturabili — come la fluidità dell'animazione, l'impatto della colonna sonora, la fedeltà della sceneggiatura o le performance dei doppiatori — non possono essere mappati. Questo spiega la parziale difficoltà dei regressori nel tracciare punteggi estremi (es. capolavori con score > 9.0 o flop < 3.0), che vengono fisiologicamente attratti verso la media globale del gradimento . 

Nonostante questo limite, un MAE inferiore a **0.50** (pari a mezzo punto sulla scala MAL 1-10) dimostra che i metadati produttivi racchiudono un forte segnale predittivo sul potenziale successo commerciale e di critica dell'opera.

---
*Progetto realizzato per l'esame di Machine Learning - Corso di Laurea in Ingegneria Informatica - Curriculum Robotics*