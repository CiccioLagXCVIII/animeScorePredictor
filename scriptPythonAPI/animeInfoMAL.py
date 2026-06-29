import requests
import time
import json

# --- CONFIGURAZIONE ---
INPUT_FILE = './fileTestoAnime/startNotAvailable.txt'
OUTPUT_FILE = './fileTestoAnime/startNotAvailableCorrected.txt'
CLIENT_ID = 'fd48cb2b316cc89e4eb07905d860f7d5'

HEADERS = {
    'X-MAL-CLIENT-ID': CLIENT_ID
}

# Lettura sequenziale del file di input
with open(INPUT_FILE, 'r', encoding='utf-8') as f:
    animeList = [line.strip() for line in f if line.strip()]

# Apertura file di output in modalità scrittura
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f_out:
    
    for anime in animeList:
        # Endpoint MAL v2
        # Richiediamo esplicitamente i campi necessari per popolare il dizionario
        fields = "id,title,alternative_titles,main_picture,start_date,end_date,synopsis,mean,rank,popularity,num_list_users,num_scoring_users,nsfw,created_at,updated_at,media_type,status,genres,my_list_status,num_episodes,start_season,broadcast,source,average_episode_duration,rating,studios"
        url = f"https://api.myanimelist.net/v2/anime?q={anime}&limit=1&fields={fields}"
        
        try:
            response = requests.get(url, headers=HEADERS)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('data') and len(data['data']) > 0:
                    info = data['data'][0]['node']
                    
                    # Estrazione adattata per MAL v2
                    studiosList = [studio.get('name') for studio in info.get('studios', [])]
                    studioJin = ", ".join(studiosList)

                    genresList = [gen.get('name') for gen in info.get('genres', [])]
                    genreJin = ", ".join(genresList)

                    # Struttura dati (alcuni campi in MAL v2 hanno nomi diversi da Jikan)
                    animeFeature = {
                        "anime_id": info.get('id'),
                        "title": info.get('title'),
                        "type": info.get('media_type'),
                        "source": info.get('source'),
                        "episodes": info.get('num_episodes'),
                        "aired": f"{info.get('start_date')} to {info.get('end_date')}",
                        "contentRating": info.get('rating'),
                        "score": info.get('mean'),
                        "rank": info.get('rank'),
                        "popularity": info.get('popularity'),
                        "studio": studioJin,
                        "genre": genreJin,
                    }
                    
                    # Scrittura nel file di output
                    startDate = info.get('start_date')
                    finishDate = info.get('end_date')

                    if startDate:
                        datesList = [str(startDate), str(finishDate)]
                        row = f"{anime}: {datesList}\n"
                        f_out.write(row)
                    else:
                        print(f"{anime} Data Di Start Non Trovata! Skipping...")

                else:
                    print(f"[VUOTO] Nessun Risultato Trovato Per: {anime}")
                    
            elif response.status_code == 429:
                print(f"[RATE LIMIT] Troppe Richieste! Errore Su: {anime}")
            else:
                print(f"[ERRORE] Status {response.status_code} Su: {anime}")

        except Exception as e:
            print(f"[ECCEZIONE] Errore Durante La Richiesta Per {anime}: {e}")

        time.sleep(0.5)

print(f"\nOperazione Completata! Risultati Salvati In {OUTPUT_FILE}")