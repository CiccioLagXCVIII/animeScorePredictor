import os
import sys
import glob

def initEnvironment():
    """Impostazione Delle Variabili D'Ambiente"""
    
    # Iniezione Dinamica Del Percorso Librerie NVIDIA Per Risolvere Il Problema WSL2
    try:
        nv_base = next(p for p in sys.path if 'site-packages' in p) + '/nvidia'
        nvidia_libs = ':'.join(glob.glob(nv_base + '/*/lib'))
        os.environ['LD_LIBRARY_PATH'] = nvidia_libs + ':' + os.environ.get('LD_LIBRARY_PATH', '')
    except StopIteration:
        pass

    # Variabili D'Ambiente Per TensorFlow Per Ridurre La Verbosità Dei Log
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
    os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
    os.environ["AUTOGRAPH_VERBOSITY"] = "0"
    os.environ["ABSL_LOGGING_MIN_INFO_LEVEL"] = "3"
    os.environ["TF_CPP_MAX_VLOG_LEVEL"] = "0"

def setupHardware():
    """Configurazione GPU Con Soppressione Log Di Basso Livello (C++/Abseil)"""
    
    # Si Salvano I File Descriptor Originali
    original_stderr_fd = os.dup(sys.stderr.fileno())
    t_null = os.open(os.devnull, os.O_WRONLY)
    
    # Variabili Di Stato Per Il Recupero Dati
    gpus =[]
    gpuName = "Sconosciuta"
    computeCap = (0, 0)
    tfVersion = "N/D"

    try:
        # Svuota I Buffer Di Python Prima Del Reindirizzamento Di Sistema
        sys.stderr.flush()
        
        # Applica Reindirizzamento Forzato A Livello OS (File Descriptor 2)
        os.dup2(t_null, sys.stderr.fileno())

        # L'Import Deve Avvenire All'Interno Del Blocco Silenziato
        import tensorflow as tf
        tfVersion = tf.__version__
        
        # Inizializzazione Fisica E Probing Dell'Hardware
        # È In Questo Momento Che Di Solito Scattano I Warning JIT/Blackwell
        gpus = tf.config.list_physical_devices("GPU")
        
        if gpus:
            for gpu in gpus:
                tf.config.experimental.set_memory_growth(gpu, True)
            tf.config.set_visible_devices(gpus[0], "GPU")
            
            # Recupero Dettagli Tecnici
            details = tf.config.experimental.get_device_details(gpus[0])
            gpuName = details.get('device_name', 'GPU Sconosciuta')
            computeCap = details.get('compute_capability', (0, 0))
    
    except Exception as e:
        # Ripristino Immediato In Caso Di Errore Per Visualizzare Il Problema
        os.dup2(original_stderr_fd, sys.stderr.fileno())
        print(f"Errore Durante Il Setup Hardware: {e}")
    
    finally:
        # Svuota Eventuali Buffer Rimasti E Ripristina Lo Standard Error
        sys.stderr.flush()
        os.dup2(original_stderr_fd, sys.stderr.fileno())
        
        # Chiusura Dei File Descriptor Temporanei
        os.close(t_null)
        os.close(original_stderr_fd)

    # AA Output Pulito Sulla Configurazione Hardware Rilevata
    print("\033[96m" + "=" * 60)
    print(f"TensorFlow Version: {tfVersion}")
    
    if gpus:
        print(f"Modalità:       [ GPU MODE ]")
        print(f"Dispositivo:    {gpuName}")
        print(f"Architettura:   Compute Capability {computeCap[0]}.{computeCap[1]}")
        print(f"Configurazione: {len(gpus)} Physical GPU rilevata/e")
        
        if computeCap[0] >= 12:
            print("\nNota: Architettura Blackwell Rilevata!")
            print("Il Primo Avvio Di Un Modello Potrebbe Richiedere Qualche Minuto Per La Compilazione JIT.")
    else:
        print("Modalità: [ CPU MODE ]")
        print("Nessuna GPU Rilevata.")
        
    print("=" * 60 + "\033[0m")