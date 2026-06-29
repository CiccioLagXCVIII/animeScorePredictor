import requests
import time
import json # Aggiunto per salvare i dati in modo strutturato

# --- CONFIGURAZIONE ---
inputFile = "openEndingTheme"

folderPath = "./fileTestoAnime/"
INPUT_PATH = folderPath + inputFile + ".txt"
OUTPUT_PATH = folderPath + inputFile + "Correct.txt"

# Lettura sequenziale del file di input
with open(INPUT_PATH, 'r', encoding='utf-8') as f:
    animeList = [line.strip() for line in f if line.strip()]

# Apertura file di output in modalità scrittura
with open(OUTPUT_PATH, 'w', encoding='utf-8') as f_out:
    
    for mal_id in animeList:
        # Usiamo l'API di Jikan, non serve il Client ID di MAL
        url = f"https://api.jikan.moe/v4/anime/{mal_id}/full"
        
        try:
            response = requests.get(url) # Nessun header richiesto
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('data') and len(data['data']) > 0:
                    # AA Nodo Con Le Info Dell'Anime
                    info = data['data']
                    
                    # AA Dizionario Con Tutte Le Feature Di animeDataset.csv
                    # BB Estrazione E Formattazione Feature

                    # CC Estrazione Produttori
                    producersList = []
                    for prod in info.get('producers',[]):
                        if prod.get('name'):
                            producersList.append(prod.get('name'))
                    producerJin = ", ".join(producersList)

                    # CC Estrazione Licensors
                    licensorsList =[]
                    for lic in info.get('licensors',[]):
                        if lic.get('name'):
                            licensorsList.append(lic.get('name'))
                    licensorJin = ", ".join(licensorsList)

                    # CC Estrazione Studi Di Animazione
                    studiosList =[]
                    for studio in info.get('studios',[]):
                        if studio.get('name'):
                            studiosList.append(studio.get('name'))
                    studioJin = ", ".join(studiosList)

                    # CC Estrazione Generi
                    genresList = []
                    for gen in info.get('genres',[]):
                        if gen.get('name'):
                            genresList.append(gen.get('name'))
                    for expGen in info.get('explicit_genres',[]):
                        if expGen.get('name'):
                            genresList.append(expGen.get('name'))
                    genreJin = ", ".join(genresList)

                    # BB Si Usa .get() Per Evitare KeyError Se Una Feature Manca Per Un Determinato Anime.
                    animeFeature = {
                        "anime_id": info.get('mal_id'),
                        "title": info.get('title'),
                        "title_english": info.get('title_english'),
                        "title_japanese": info.get('title_japanese'),
                        "title_synonyms": ", ".join(info.get('title_synonyms',[])),
                        "image_url": info.get('images', {}).get('jpg', {}).get('large_image_url'),
                        "type": info.get('type'),
                        "source": info.get('source'),
                        "episodes": info.get('episodes'),
                        "airing": info.get('airing'),
                        "aired_string": info.get('aired', {}).get('string'),
                        "aired": f"{info.get('aired', {}).get('from')} to {info.get('aired', {}).get('to')}",
                        "episodeDuration": info.get('duration'),
                        "contentRating": info.get('rating'),
                        "score": info.get('score'),
                        "scored_by": info.get('scored_by'),
                        "rank": info.get('rank'),
                        "popularity": info.get('popularity'),
                        "members": info.get('members'),
                        "favorites": info.get('favorites'),
                        "background": info.get('background'),
                        "premiered": f"{info.get('season', '')} {info.get('year', '')}".strip(),
                        "broadcast": info.get('broadcast', {}).get('string'),
                        # DD Le Relazioni Non Sempre Sono Disponibili Con L'Endpoint v4
                        "related": "N/A", 
                        "producer": producerJin,
                        "licensor": licensorJin,
                        "studio": studioJin,
                        "genre": genreJin,
                        "opening_theme": info.get('theme', {}).get('openings', []),
                        "ending_theme": info.get('theme', {}).get('endings', [])
                    }
                    
                    # AA Scrittuta Nel File Di Output
                    opening = info.get('theme', {}).get('openings', [])
                    ending = info.get('theme', {}).get('endings', [])

                    row = f"{{'mal_id': {mal_id}, 'opening': {opening}, 'ending': {ending}}}"
                    f_out.write(row + "\n")
                    print(f"[OK] Dati Estratti Per: {mal_id}")
                    
                else:
                    print(f"[VUOTO] Nessun Risultato Trovato Per: {mal_id}")
                    
            elif response.status_code == 429:
                print(f"[RATE LIMIT] Troppe Richieste, Rallenta! Errore Su: {mal_id}")
                print(f"[ERRORE] Status {response.status_code} Su: {mal_id}")

        except Exception as e:
            print(f"[ECCEZIONE] Errore Durante La Richiesta Per {mal_id}: {e}")

        # FONDAMENTALE per Jikan API: pausa obbligatoria per non essere bannati
        # Il limite è di max 3 richieste al secondo, ma con 1.5 secondi vai sul sicuro
        time.sleep(0.5)

print(f"\nOperazione Completata! Risultati Salvati In {OUTPUT_PATH}")