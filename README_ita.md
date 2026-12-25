<!-- =============================================================================
NEXUSWAVE-CORE
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/NEXUSWAVE_BANNER.svg" alt="NEXUSWAVE-CORE banner" width="100%">
</p>

# NEXUSWAVE-CORE

<p align="center">
  <a href="README.md">English</a> |
  <a href="README_spa.md">Español</a> |
  <a href="README_deu.md">Deutsch</a> |
  <a href="README_fra.md">Français</a> |
  <b>Italiano</b> |
  <a href="README_jpn.md">日本語</a> |
  <a href="README_zho.md">简体中文</a> |
  <a href="README_por.md">Português</a>
</p>

### Contratti, modelli e schemi condivisi di NEXUSWAVE

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL--3.0--or--later-0284c7.svg" alt="License">
  <img src="https://img.shields.io/badge/Version-0.0.4-1d4ed8.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-scaffolding-94a3b8.svg" alt="Maturity">
</p>

---

**A che punto è:** versione 0.0.4. Finora ci sono i primi pezzi della catena audio, provati solo con test automatici e in simulazione; le altre funzioni descritte sotto sono previste. Nulla è stato provato su hardware reale.

| | |
|---|---|
| Test | 96 (`unittest`) |

## Panoramica

NEXUSWAVE è una piattaforma modulare di nodi, sottosistemi e strumenti per generare, elaborare, distribuire, sorvegliare e controllare la radiodiffusione FM analogica. Lavora con MPX in banda base; non genera né amplifica RF.

L'unica fonte di verità per i messaggi dell'ecosistema: l'involucro dei messaggi, gli schemi JSON di identità, capacità, stato, comandi, allarmi, configurazione e telemetria, i nomi dei topic MQTT ed esempi accettati e rifiutati. Contiene anche il contratto dello stato della catena: uno schema con esempi accettati e rifiutati, lo stato complessivo di una catena (il suo stadio più grave), un costruttore di messaggi di stato della catena e un controllo di compatibilità della versione dello schema, con le regole lette da un file di criteri. Un catalogo degli allarmi dà a ogni codice la gravità abituale e un titolo e un'azione nelle otto lingue, e un allarme può indicare il nodo a cui si riferisce. Ha anche un modello delle catene principale e di riserva, per la simulazione: lo stato di ogni ramo, regole di commutazione con blocchi e comando manuale, rilevamento del doppio attivo e un registro degli eventi; sceglie solo un ramo e non accende mai la RF. Un messaggio di telemetria può dichiarare che i suoi valori sono simulati. Il contratto ha anche il rapporto del nodo di un trasmettitore (transmitter.status) e descrive il comando di potenza che riceve.

## Stato del progetto

🟢 Fatto e verificato · 🟡 Funziona con limiti noti · 🟠 Parziale o non verificato · 🔴 Non fatto

| Area | Stato | Cosa significa |
|---|---|---|
| Software | 🟠 | Scritto in parte: lo stato della catena audio è fatto e provato in simulazione; le altre funzioni previste non sono scritte. |
| Test | 🟠 | Test automatici con dati sintetici e sostituti; nessun apparecchio reale, nessun broker reale e nessun browser. |
| Hardware | 🔴 | Nulla è stato eseguito su hardware reale. |
| Documentazione | 🟠 | Otto README e prime note; crescerà con il codice. |

## Ambito previsto

- Schemi JSON versionati e un piccolo validatore senza dipendenze
- Nomi dei topic MQTT condivisi da nodi e server
- Esempi di conformità contro cui provare ogni componente

## Architettura

<p align="center">
  <img src="images/architecture.svg" alt="NEXUSWAVE-CORE - Architettura" width="100%">
</p>

Parti principali: Envelope, Schemas, MQTT topics, Conformance cases.

## Struttura del repository

<p align="center">
  <img src="images/repository-structure.svg" alt="NEXUSWAVE-CORE - Struttura del repository" width="100%">
</p>

## Per iniziare

Clona il repository ed esegui il controllo e i test (Python 3.11 o superiore; gli altri strumenti dipendono dal linguaggio del repository):

```bash
git clone https://github.com/JuanenRac/NEXUSWAVE-CORE.git
cd NEXUSWAVE-CORE
python tools/nexuswave_ci_validate.py
python tools/nexuswave_project_tool.py build-test .
```

## Regole di base

- Qui nulla è validato su hardware reale; i risultati vengono da documenti, test o simulatori.
- Le protezioni critiche sono fisiche o in un controllore indipendente; nessun ruolo o comando le esclude e ogni nodo resta autonomo.
- Al banco usa un carico fittizio o nessuno stadio RF e rispetta la legge del tuo paese.

## Repository collegati

**NEXUSWAVE** è formato da repository indipendenti. Ognuno ha la sua versione, i suoi test e il suo README; questa è l'intera famiglia:

* **[NEXUSWAVE-DOCS](https://github.com/JuanenRac/NEXUSWAVE-DOCS)** - Documentazione, marchio e generatore di README di NEXUSWAVE
* **NEXUSWAVE-CORE** (questo repository) - Contratti, modelli e schemi condivisi di NEXUSWAVE
* **[NEXUSWAVE-API](https://github.com/JuanenRac/NEXUSWAVE-API)** - Contratto HTTP, WebSocket e MQTT versionato di NEXUSWAVE
* **[NEXUSWAVE-SDK](https://github.com/JuanenRac/NEXUSWAVE-SDK)** - Librerie client dell'API di NEXUSWAVE
* **[NEXUSWAVE-TEST](https://github.com/JuanenRac/NEXUSWAVE-TEST)** - Simulatori, vettori di conformità e banchi di NEXUSWAVE
* **[NEXUSWAVE-AUDIO-DSP](https://github.com/JuanenRac/NEXUSWAVE-AUDIO-DSP)** - Algoritmi DSP riutilizzabili e motori MPX e RDS
* **[NEXUSWAVE-FIRMWARE](https://github.com/JuanenRac/NEXUSWAVE-FIRMWARE)** - Software embedded comune dei nodi NEXUSWAVE
* **[NEXUSWAVE-NODE-IP-MPX](https://github.com/JuanenRac/NEXUSWAVE-NODE-IP-MPX)** - Audio IP in MPX stereo e RDS
* **[NEXUSWAVE-NODE-RDS](https://github.com/JuanenRac/NEXUSWAVE-NODE-RDS)** - Nodo di generazione RDS
* **[NEXUSWAVE-NODE-AUDIO-PROCESSOR](https://github.com/JuanenRac/NEXUSWAVE-NODE-AUDIO-PROCESSOR)** - Nodo di elaborazione audio e ridondanza delle sorgenti
* **[NEXUSWAVE-NODE-MONITOR](https://github.com/JuanenRac/NEXUSWAVE-NODE-MONITOR)** - Monitor e analizzatore di audio, MPX e RDS
* **[NEXUSWAVE-NODE-TRANSMITTER-CONTROL](https://github.com/JuanenRac/NEXUSWAVE-NODE-TRANSMITTER-CONTROL)** - Telemetria, allarmi e controllo autorizzato dei trasmettitori
* **[NEXUSWAVE-SERVER](https://github.com/JuanenRac/NEXUSWAVE-SERVER)** - Server API di NEXUSWAVE
* **[NEXUSWAVE-NETWORK](https://github.com/JuanenRac/NEXUSWAVE-NETWORK)** - Trasporto, rilevamento e comunicazione sicura
* **[NEXUSWAVE-MONITORING](https://github.com/JuanenRac/NEXUSWAVE-MONITORING)** - Servizio di telemetria e allarmi del server
* **[NEXUSWAVE-UI](https://github.com/JuanenRac/NEXUSWAVE-UI)** - Componenti web condivisi e regole di design
* **[NEXUSWAVE-STUDIO](https://github.com/JuanenRac/NEXUSWAVE-STUDIO)** - Console web di NEXUSWAVE
* **[NEXUSWAVE-HMI-LOCAL](https://github.com/JuanenRac/NEXUSWAVE-HMI-LOCAL)** - Schermo tattile locale di esercizio
* **[NEXUSWAVE-HARDWARE](https://github.com/JuanenRac/NEXUSWAVE-HARDWARE)** - Elettronica, meccanica e catena MPX analogica
* **[NEXUSWAVE-TOOLS](https://github.com/JuanenRac/NEXUSWAVE-TOOLS)** - Utilità di prova, diagnostica e manutenzione
* **[NEXUSWAVE-UPDATER](https://github.com/JuanenRac/NEXUSWAVE-UPDATER)** - Installa e aggiorna NEXUSWAVE su un computer
* **[NEXUSWAVE-ANDROID](https://github.com/JuanenRac/NEXUSWAVE-ANDROID)** - Controllo remoto e supervisione su Android
* **[NEXUSWAVE-IOS](https://github.com/JuanenRac/NEXUSWAVE-IOS)** - Gestione e monitoraggio remoti su iPhone
* **[NEXUSWAVE-WATCH-ANDROID](https://github.com/JuanenRac/NEXUSWAVE-WATCH-ANDROID)** - Stato e allarmi su un orologio Wear OS

## 👤 Autore

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## Licenza

GPL-3.0-or-later. Vedi [LICENSE](LICENSE). Controlla le licenze del codice di terzi prima di riutilizzarlo.
