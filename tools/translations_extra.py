"""Spanish and Italian for the settings screens: English text -> translation (see translations.py)."""

ES = {
    "Home in Review is already set up.": "Home in Review ya está configurado.",
    "A monthly report of your home, made from your energy dashboard, local weather and indoor sensors. Reports appear in the sidebar.": "Un informe mensual de tu hogar, creado a partir del panel de energía, el tiempo local y los sensores interiores. Los informes aparecen en la barra lateral.",
    "Months to generate from history": "Meses a generar del historial",
    "Earlier months are generated in the background from long-term statistics. Use 0 to skip.": "Los meses anteriores se generan en segundo plano a partir de las estadísticas a largo plazo. Usa 0 para omitirlo.",
    "Home in Review options": "Opciones de Home in Review",
    "Settings": "Ajustes",
    "Add your own figure": "Añadir una cifra propia",
    "Remove your own figures": "Quitar cifras propias",
    "Open a section to change it. Saving closes this window.": "Abre una sección para cambiarla. Al guardar se cierra esta ventana.",
    "Schedule and notifications": "Programación y notificaciones",
    "Notify when a report is ready": "Notificar cuando un informe esté listo",
    "Day of the month": "Día del mes",
    "Time": "Hora",
    "Year review starts in": "El resumen anual empieza en",
    "The notification opens the report.": "La notificación abre el informe.",
    "Last month's report is made on this day.": "Este día se crea el informe del mes anterior.",
    "January for a calendar year; for example July for a heating season or the month your energy contract starts.": "Enero para un año natural; por ejemplo julio para una temporada de calefacción o el mes en que empieza tu contrato de energía.",
    "Energy, costs and heat pump": "Energía, costes y bomba de calor",
    "Fixed energy costs per day": "Costes fijos de energía por día",
    "Fixed energy costs per month": "Costes fijos de energía por mes",
    "Largest plausible grid use per hour": "Consumo de red máximo plausible por hora",
    "Heat pump electricity": "Electricidad de la bomba de calor",
    "Heat delivered by the heat pump": "Calor entregado por la bomba de calor",
    "Optional, including tax: standing charges and grid fees.": "Opcional, con impuestos: término fijo y peajes de red.",
    "Optional, including tax. Use a negative amount for a fixed tax credit.": "Opcional, con impuestos. Usa un importe negativo para una bonificación fija.",
    "Meter jumps above this per hour are treated as glitches. Roughly your connection: 3 × 25 A ≈ 17 kWh, 3 × 35 A ≈ 24 kWh, 1 × 40 A ≈ 9 kWh.": "Los saltos del contador por encima de este valor por hora se consideran errores. Aproximadamente tu acometida: 3 × 25 A ≈ 17 kWh, 3 × 35 A ≈ 24 kWh, 1 × 40 A ≈ 9 kWh.",
    "Any brand: one or more energy sensors (the heat pump's own integration, a kWh meter or smart plug, e.g. compressor and backup heater). Adds a heat pump slide with electricity per degree day.": "Cualquier marca: uno o varios sensores de energía (la integración de la propia bomba, un contador o un enchufe inteligente, p. ej. compresor y resistencia de apoyo). Añade una diapositiva de la bomba de calor con electricidad por grado-día.",
    "Optional: energy sensors for heat delivered (many brands report heating and hot water separately; choose both). Adds the COP.": "Opcional: sensores de energía del calor entregado (muchas marcas separan calefacción y agua caliente; elige ambos). Añade el COP.",
    "Indoor climate and weather": "Clima interior y tiempo",
    "Areas that are not indoors": "Zonas que no son interiores",
    "Outdoor temperature sensor": "Sensor de temperatura exterior",
    "Use Open-Meteo for weather": "Usar Open-Meteo para el tiempo",
    "Rain gauge": "Pluviómetro",
    "Sensors in these areas are left out of the indoor climate. Empty = count everything.": "Los sensores de estas zonas no cuentan para el clima interior. Vacío = contar todo.",
    "Optional. Any temperature sensor with history; replaces the modelled temperature.": "Opcional. Cualquier sensor de temperatura con historial; sustituye la temperatura modelada.",
    "Free weather archive for your area (location rounded to ~10 km). Off: only your own sensors, without normals or sunshine.": "Archivo meteorológico gratuito para tu zona (ubicación redondeada a ~10 km). Desactivado: solo tus propios sensores, sin valores normales ni horas de sol.",
    "Optional. A precipitation sensor that counts up (total); replaces the modelled rainfall.": "Opcional. Un sensor de precipitación acumulada (total); sustituye la lluvia modelada.",
    "Car": "Coche",
    "Odometer (one per car)": "Cuentakilómetros (uno por coche)",
    "Charger energy": "Energía del cargador",
    "Grafana URL": "URL de Grafana",
    "Service account token": "Token de la cuenta de servicio",
    "Name of your home geofence": "Nombre de tu geovalla de casa",
    "evcc URL": "URL de evcc",
    "Used to count charging at home. Empty: a geofence called Home (or its translation).": "Para contar la carga en casa. Vacío: una geovalla llamada Home (o su traducción).",
    "Optional, e.g. http://192.168.1.10:7070. Adds charging sessions, cost and solar share per vehicle.": "Opcional, p. ej. http://192.168.1.10:7070. Añade sesiones de carga, coste y proporción solar por vehículo.",
    "Any car: choose its odometer (from the car's own integration) and your charger's energy sensor. Richer sources, used first when filled in: TeslaMate (trips, Wh/km; Grafana URL and a token of a Viewer service account) and evcc (charging sessions, cost, solar share).": "Cualquier coche: elige su cuentakilómetros (de la integración del coche) y el sensor de energía de tu cargador. Fuentes más completas, con prioridad si se rellenan: TeslaMate (trayectos, Wh/km; URL de Grafana y token de una cuenta de servicio Viewer) y evcc (sesiones de carga, coste, proporción solar).",
    "AI summary": "Resumen con IA",
    "AI Task entity": "Entidad de tarea de IA",
    "Extra instructions": "Instrucciones adicionales",
    "Optional, e.g. the tone of voice or who lives in the house.": "Opcional, p. ej. el tono o quién vive en la casa.",
    "Optional: a short written summary at the start of each report, by your own AI Task entity. Only the report's figures are sent.": "Opcional: un breve resumen escrito al inicio de cada informe, hecho por tu propia entidad de tarea de IA. Solo se envían las cifras del informe.",
    "Shown on a 'Your figures' slide, compared with earlier months.": "Se muestra en una diapositiva «Tus cifras», comparada con meses anteriores.",
    "Name": "Nombre", "Statistic": "Estadística", "Calculation": "Cálculo",
    "Threshold (for hours or days above)": "Umbral (para horas o días por encima)",
    "Unit": "Unidad", "Decimals": "Decimales", "Figures to remove": "Cifras a quitar", "Choose a statistic.": "Elige una estadística.",
    "January": "enero", "February": "febrero", "March": "marzo", "April": "abril", "May": "mayo", "June": "junio",
    "July": "julio", "August": "agosto", "September": "septiembre", "October": "octubre", "November": "noviembre",
    "December": "diciembre",
    "Total (increase)": "Total (aumento)", "Average": "Media", "Highest": "Máximo", "Lowest": "Mínimo",
    "Hours above threshold": "Horas por encima del umbral", "Days above threshold": "Días por encima del umbral",
    "Generate report": "Generar informe",
    "Collects (or re-collects) the report for one month.": "Genera (o vuelve a generar) el informe de un mes.",
    "Month": "Mes", "As YYYY-MM. Defaults to last month.": "Como AAAA-MM. Por defecto, el mes anterior.",
    "Notify": "Notificar", "Send the configured notifications.": "Enviar las notificaciones configuradas.",
    "Backfill reports": "Generar informes anteriores",
    "Generates reports for earlier months in the background.": "Genera informes de meses anteriores en segundo plano.",
    "Months": "Meses", "How many months to look back.": "Cuántos meses hacia atrás.",
    "Overwrite": "Sobrescribir",
    "Also re-make months that already have a report (after an update or a change in options).": "Vuelve a generar también los meses que ya tienen informe (tras una actualización o un cambio de opciones).",
}

IT = {
    "Home in Review is already set up.": "Home in Review è già configurato.",
    "A monthly report of your home, made from your energy dashboard, local weather and indoor sensors. Reports appear in the sidebar.": "Un resoconto mensile della tua casa, creato dalla dashboard energia, dal meteo locale e dai sensori interni. I resoconti compaiono nella barra laterale.",
    "Months to generate from history": "Mesi da generare dallo storico",
    "Earlier months are generated in the background from long-term statistics. Use 0 to skip.": "I mesi precedenti vengono generati in background dalle statistiche a lungo termine. Usa 0 per saltare.",
    "Home in Review options": "Opzioni di Home in Review",
    "Settings": "Impostazioni",
    "Add your own figure": "Aggiungi un dato personale",
    "Remove your own figures": "Rimuovi dati personali",
    "Open a section to change it. Saving closes this window.": "Apri una sezione per modificarla. Salvando la finestra si chiude.",
    "Schedule and notifications": "Pianificazione e notifiche",
    "Notify when a report is ready": "Notifica quando un resoconto è pronto",
    "Day of the month": "Giorno del mese",
    "Time": "Ora",
    "Year review starts in": "Il riepilogo annuale inizia a",
    "The notification opens the report.": "La notifica apre il resoconto.",
    "Last month's report is made on this day.": "In questo giorno viene creato il resoconto del mese precedente.",
    "January for a calendar year; for example July for a heating season or the month your energy contract starts.": "Gennaio per l'anno solare; ad esempio luglio per una stagione di riscaldamento o il mese in cui inizia il contratto energetico.",
    "Energy, costs and heat pump": "Energia, costi e pompa di calore",
    "Fixed energy costs per day": "Costi fissi dell'energia al giorno",
    "Fixed energy costs per month": "Costi fissi dell'energia al mese",
    "Largest plausible grid use per hour": "Massimo prelievo plausibile dalla rete per ora",
    "Heat pump electricity": "Elettricità della pompa di calore",
    "Heat delivered by the heat pump": "Calore fornito dalla pompa di calore",
    "Optional, including tax: standing charges and grid fees.": "Facoltativo, IVA inclusa: quota fissa e oneri di rete.",
    "Optional, including tax. Use a negative amount for a fixed tax credit.": "Facoltativo, IVA inclusa. Usa un importo negativo per uno sconto fisso.",
    "Meter jumps above this per hour are treated as glitches. Roughly your connection: 3 × 25 A ≈ 17 kWh, 3 × 35 A ≈ 24 kWh, 1 × 40 A ≈ 9 kWh.": "I salti del contatore oltre questo valore orario sono considerati errori. Circa il tuo allaccio: 3 × 25 A ≈ 17 kWh, 3 × 35 A ≈ 24 kWh, 1 × 40 A ≈ 9 kWh.",
    "Any brand: one or more energy sensors (the heat pump's own integration, a kWh meter or smart plug, e.g. compressor and backup heater). Adds a heat pump slide with electricity per degree day.": "Qualsiasi marca: uno o più sensori di energia (l'integrazione della pompa, un contatore o una presa smart, ad es. compressore e resistenza integrativa). Aggiunge una slide della pompa di calore con l'elettricità per grado giorno.",
    "Optional: energy sensors for heat delivered (many brands report heating and hot water separately; choose both). Adds the COP.": "Facoltativo: sensori di energia del calore fornito (molte marche separano riscaldamento e acqua calda; scegli entrambi). Aggiunge il COP.",
    "Indoor climate and weather": "Clima interno e meteo",
    "Areas that are not indoors": "Aree che non sono interne",
    "Outdoor temperature sensor": "Sensore di temperatura esterna",
    "Use Open-Meteo for weather": "Usa Open-Meteo per il meteo",
    "Rain gauge": "Pluviometro",
    "Sensors in these areas are left out of the indoor climate. Empty = count everything.": "I sensori in queste aree sono esclusi dal clima interno. Vuoto = conta tutto.",
    "Optional. Any temperature sensor with history; replaces the modelled temperature.": "Facoltativo. Qualsiasi sensore di temperatura con storico; sostituisce la temperatura modellata.",
    "Free weather archive for your area (location rounded to ~10 km). Off: only your own sensors, without normals or sunshine.": "Archivio meteo gratuito per la tua zona (posizione arrotondata a ~10 km). Disattivato: solo i tuoi sensori, senza valori normali né soleggiamento.",
    "Optional. A precipitation sensor that counts up (total); replaces the modelled rainfall.": "Facoltativo. Un sensore di precipitazione cumulativa (totale); sostituisce la pioggia modellata.",
    "Car": "Auto",
    "Odometer (one per car)": "Contachilometri (uno per auto)",
    "Charger energy": "Energia del caricatore",
    "Grafana URL": "URL di Grafana",
    "Service account token": "Token dell'account di servizio",
    "Name of your home geofence": "Nome del tuo geofence di casa",
    "evcc URL": "URL di evcc",
    "Used to count charging at home. Empty: a geofence called Home (or its translation).": "Serve a contare la ricarica a casa. Vuoto: un geofence chiamato Home (o la sua traduzione).",
    "Optional, e.g. http://192.168.1.10:7070. Adds charging sessions, cost and solar share per vehicle.": "Facoltativo, ad es. http://192.168.1.10:7070. Aggiunge sessioni di ricarica, costo e quota solare per veicolo.",
    "Any car: choose its odometer (from the car's own integration) and your charger's energy sensor. Richer sources, used first when filled in: TeslaMate (trips, Wh/km; Grafana URL and a token of a Viewer service account) and evcc (charging sessions, cost, solar share).": "Qualsiasi auto: scegli il contachilometri (dall'integrazione dell'auto) e il sensore di energia del caricatore. Fonti più ricche, usate per prime se compilate: TeslaMate (viaggi, Wh/km; URL di Grafana e token di un account di servizio Viewer) ed evcc (sessioni di ricarica, costo, quota solare).",
    "AI summary": "Riassunto con IA",
    "AI Task entity": "Entità attività IA",
    "Extra instructions": "Istruzioni aggiuntive",
    "Optional, e.g. the tone of voice or who lives in the house.": "Facoltativo, ad es. il tono o chi vive in casa.",
    "Optional: a short written summary at the start of each report, by your own AI Task entity. Only the report's figures are sent.": "Facoltativo: un breve riassunto scritto all'inizio di ogni resoconto, dalla tua entità attività IA. Vengono inviati solo i dati del resoconto.",
    "Shown on a 'Your figures' slide, compared with earlier months.": "Mostrato in una slide «I tuoi dati», confrontato con i mesi precedenti.",
    "Name": "Nome", "Statistic": "Statistica", "Calculation": "Calcolo",
    "Threshold (for hours or days above)": "Soglia (per ore o giorni sopra)",
    "Unit": "Unità", "Decimals": "Decimali", "Figures to remove": "Dati da rimuovere", "Choose a statistic.": "Scegli una statistica.",
    "January": "gennaio", "February": "febbraio", "March": "marzo", "April": "aprile", "May": "maggio", "June": "giugno",
    "July": "luglio", "August": "agosto", "September": "settembre", "October": "ottobre", "November": "novembre",
    "December": "dicembre",
    "Total (increase)": "Totale (aumento)", "Average": "Media", "Highest": "Massimo", "Lowest": "Minimo",
    "Hours above threshold": "Ore sopra la soglia", "Days above threshold": "Giorni sopra la soglia",
    "Generate report": "Genera resoconto",
    "Collects (or re-collects) the report for one month.": "Genera (o rigenera) il resoconto di un mese.",
    "Month": "Mese", "As YYYY-MM. Defaults to last month.": "Nel formato AAAA-MM. Predefinito: il mese precedente.",
    "Notify": "Notifica", "Send the configured notifications.": "Invia le notifiche configurate.",
    "Backfill reports": "Genera resoconti precedenti",
    "Generates reports for earlier months in the background.": "Genera in background i resoconti dei mesi precedenti.",
    "Months": "Mesi", "How many months to look back.": "Quanti mesi indietro.",
    "Overwrite": "Sovrascrivi",
    "Also re-make months that already have a report (after an update or a change in options).": "Rigenera anche i mesi che hanno già un resoconto (dopo un aggiornamento o una modifica delle opzioni).",
}

ES.update({
    "Runs (from power above threshold)": "Ciclos (potencia por encima del umbral)",
    "Typical length of one run": "Duración típica de un ciclo",
    "For runs only, optional: a longer block counts as several runs (e.g. 3 h for a dishwasher). Runs are counted from the hourly average power; pauses of up to 2 hours belong to the same run.": "Solo para ciclos, opcional: un bloque más largo cuenta como varios ciclos (p. ej. 3 h para un lavavajillas). Los ciclos se cuentan a partir de la potencia media horaria; las pausas de hasta 2 horas forman parte del mismo ciclo.",
})
IT.update({
    "Runs (from power above threshold)": "Cicli (potenza sopra la soglia)",
    "Typical length of one run": "Durata tipica di un ciclo",
    "For runs only, optional: a longer block counts as several runs (e.g. 3 h for a dishwasher). Runs are counted from the hourly average power; pauses of up to 2 hours belong to the same run.": "Solo per i cicli, facoltativo: un blocco più lungo conta come più cicli (ad es. 3 h per una lavastoviglie). I cicli sono contati dalla potenza media oraria; le pause fino a 2 ore fanno parte dello stesso ciclo.",
})

ES.update({
    "Only administrators can view the reports": "Solo los administradores pueden ver los informes",
    "Off: every Home Assistant user in the household can open them (they show energy use, costs and when rooms are used).": "Desactivado: cualquier usuario de Home Assistant del hogar puede abrirlos (muestran consumo, costes y uso de las estancias).",
    "Enter a valid http:// or https:// address without query or fragment.": "Introduce una dirección http:// o https:// válida, sin ? ni #.",
    "Don't put a user name or password in the address; use the token field.": "No pongas usuario ni contraseña en la dirección; usa el campo del token.",
    "The token would be sent unencrypted to an address outside your network; use https://.": "El token se enviaría sin cifrar a una dirección fuera de tu red; usa https://.",
    "Fill in both the Grafana address and the token, or neither.": "Rellena la dirección de Grafana y el token, o ninguno de los dos.",
    "At most 1000 characters.": "Como máximo 1000 caracteres.",
})
IT.update({
    "Only administrators can view the reports": "Solo gli amministratori possono vedere i resoconti",
    "Off: every Home Assistant user in the household can open them (they show energy use, costs and when rooms are used).": "Disattivato: ogni utente di Home Assistant in casa può aprirli (mostrano consumi, costi e uso degli ambienti).",
    "Enter a valid http:// or https:// address without query or fragment.": "Inserisci un indirizzo http:// o https:// valido, senza ? né #.",
    "Don't put a user name or password in the address; use the token field.": "Non inserire nome utente o password nell'indirizzo; usa il campo del token.",
    "The token would be sent unencrypted to an address outside your network; use https://.": "Il token verrebbe inviato in chiaro a un indirizzo fuori dalla tua rete; usa https://.",
    "Fill in both the Grafana address and the token, or neither.": "Compila sia l'indirizzo di Grafana sia il token, oppure nessuno dei due.",
    "At most 1000 characters.": "Al massimo 1000 caratteri.",
})

ES.update({
    "Gas for hot water and cooking per day": "Gas para agua caliente y cocina por día",
    "Optional, in your gas unit (e.g. 0.4 m³). Splits gas into heating and the rest. Empty: estimated per month from how gas use follows the degree days.": "Opcional, en tu unidad de gas (p. ej. 0,4 m³). Separa el gas en calefacción y el resto. Vacío: se estima cada mes según cómo sigue el consumo a los grados-día.",
})
IT.update({
    "Gas for hot water and cooking per day": "Gas per acqua calda e cucina al giorno",
    "Optional, in your gas unit (e.g. 0.4 m³). Splits gas into heating and the rest. Empty: estimated per month from how gas use follows the degree days.": "Facoltativo, nella tua unità del gas (ad es. 0,4 m³). Divide il gas tra riscaldamento e resto. Vuoto: stimato ogni mese da come il consumo segue i gradi giorno.",
})

ES.update({
    "Earlier months are generated in the background from long-term statistics. The suggestion covers all of last year and this year so far, so both year reviews start complete. Use 0 to skip.": "Los meses anteriores se generan en segundo plano a partir de las estadísticas a largo plazo. La sugerencia cubre todo el año pasado y este año hasta ahora, para que ambos resúmenes anuales empiecen completos. Usa 0 para omitirlo.",
    "How many months to look back. Default: back to the start of last year (in your year review's months).": "Cuántos meses hacia atrás. Por defecto: hasta el inicio del año pasado (según el mes de inicio del resumen anual).",
})
IT.update({
    "Earlier months are generated in the background from long-term statistics. The suggestion covers all of last year and this year so far, so both year reviews start complete. Use 0 to skip.": "I mesi precedenti vengono generati in background dalle statistiche a lungo termine. Il suggerimento copre tutto l'anno scorso e quest'anno finora, così entrambi i riepiloghi annuali partono completi. Usa 0 per saltare.",
    "How many months to look back. Default: back to the start of last year (in your year review's months).": "Quanti mesi indietro. Predefinito: fino all'inizio dell'anno scorso (secondo il mese di inizio del riepilogo annuale).",
})

ES.update({
    "Default theme": "Tema predeterminado",
    "Used until a viewer picks another theme at the end of a report (remembered per browser).": "Se usa hasta que alguien elige otro tema al final de un informe (se recuerda por navegador).",
    "Automatic (follows light/dark)": "Automático (sigue claro/oscuro)", "Light": "Claro", "Dark": "Oscuro", "Night": "Noche",
    "Black and white": "Blanco y negro",
    "Home Assistant (follows your Home Assistant theme)": "Home Assistant (sigue tu tema de Home Assistant)",
})
IT.update({
    "Default theme": "Tema predefinito",
    "Used until a viewer picks another theme at the end of a report (remembered per browser).": "Usato finché qualcuno sceglie un altro tema alla fine di un resoconto (memorizzato per browser).",
    "Automatic (follows light/dark)": "Automatico (segue chiaro/scuro)", "Light": "Chiaro", "Dark": "Scuro", "Night": "Notte",
    "Black and white": "Bianco e nero",
    "Home Assistant (follows your Home Assistant theme)": "Home Assistant (segue il tuo tema di Home Assistant)",
})

ES["Optional, including tax: standing charges and grid fees minus a fixed daily tax credit (may be negative)."] = "Opcional, con impuestos: término fijo y peajes menos una bonificación fija diaria (puede ser negativo)."
IT["Optional, including tax: standing charges and grid fees minus a fixed daily tax credit (may be negative)."] = "Facoltativo, IVA inclusa: quota fissa e oneri di rete meno uno sconto fisso giornaliero (può essere negativo)."

ES.update({
    "Heating threshold for degree days": "Umbral de calefacción para grados-día",
    "Optional. Days with an average temperature below this count as heating days. Empty: 18 °C (65 °F). To compare with another service, use the same value it uses.": "Opcional. Los días con una temperatura media inferior cuentan como días de calefacción. Vacío: 18 °C (65 °F). Para comparar con otro servicio, usa el mismo valor que ese servicio.",
    "Weighted degree days (Dutch method)": "Grados-día ponderados (método neerlandés)",
    "November to February count ×1.1, March and October ×1.0, April to September ×0.8: the weighting commonly used in the Netherlands to compare gas use. Earlier months are updated automatically.": "Noviembre a febrero ×1,1, marzo y octubre ×1,0, abril a septiembre ×0,8. Los meses anteriores se actualizan automáticamente.",
})
IT.update({
    "Heating threshold for degree days": "Soglia di riscaldamento per i gradi giorno",
    "Optional. Days with an average temperature below this count as heating days. Empty: 18 °C (65 °F). To compare with another service, use the same value it uses.": "Facoltativo. I giorni con temperatura media inferiore contano come giorni di riscaldamento. Vuoto: 18 °C (65 °F). Per confrontare con un altro servizio, usa lo stesso valore di quel servizio.",
    "Weighted degree days (Dutch method)": "Gradi giorno ponderati (metodo olandese)",
    "November to February count ×1.1, March and October ×1.0, April to September ×0.8: the weighting commonly used in the Netherlands to compare gas use. Earlier months are updated automatically.": "Da novembre a febbraio ×1,1, marzo e ottobre ×1,0, da aprile a settembre ×0,8. I mesi precedenti vengono aggiornati automaticamente.",
})

ES.update({
    "Hide slides": "Ocultar diapositivas",
    "Slides you don't want to see, in the monthly reports and the year review. The figures are still collected, so you can show them again at any time.": "Diapositivas que no quieres ver, en los informes mensuales y el resumen anual. Las cifras se siguen recopilando, así que puedes volver a mostrarlas cuando quieras.",
    "In short (AI summary)": "En resumen (resumen de IA)", "Electricity": "Electricidad", "Costs": "Costes", "Solar": "Solar",
    "Batteries": "Baterías", "Where it went (devices)": "Adónde fue (aparatos)", "Heat pump": "Bomba de calor", "Car": "Coche",
    "Daily rhythm": "Ritmo diario", "Weather": "Tiempo", "Indoors": "Interior", "Water": "Agua", "Gas": "Gas",
    "Your figures": "Tus cifras",
})
IT.update({
    "Hide slides": "Nascondi diapositive",
    "Slides you don't want to see, in the monthly reports and the year review. The figures are still collected, so you can show them again at any time.": "Diapositive che non vuoi vedere, nei resoconti mensili e nel riepilogo annuale. I dati vengono comunque raccolti, quindi puoi mostrarle di nuovo in qualsiasi momento.",
    "In short (AI summary)": "In breve (riassunto IA)", "Electricity": "Elettricità", "Costs": "Costi", "Solar": "Solare",
    "Batteries": "Batterie", "Where it went (devices)": "Dove è andata (dispositivi)", "Heat pump": "Pompa di calore", "Car": "Auto",
    "Daily rhythm": "Ritmo quotidiano", "Weather": "Meteo", "Indoors": "Interni", "Water": "Acqua", "Gas": "Gas",
    "Your figures": "I tuoi dati",
})

EXTRA = {"es": ES, "it": IT}

ES.update({
    "Gas boiler: hot water active": "Caldera de gas: agua caliente activa",
    "Optional: the gas boiler's hot-water status (e.g. OpenTherm). With this and/or the heating status, gas is split per hour from what the boiler was doing instead of being estimated from the weather. A sensor adds up the hours; it is used once it has measured at least 7 days of a month.": "Opcional: el estado de agua caliente de la caldera de gas (p. ej. OpenTherm). Con este y/o el estado de calefacción, el gas se reparte por horas según lo que hacía la caldera, en lugar de estimarse a partir del tiempo. Un sensor suma las horas; se usa en cuanto ha medido al menos 7 días de un mes.",
    "Gas boiler: heating active": "Caldera de gas: calefacción activa",
    "Optional: the gas boiler's central-heating status (binary sensor), or a thermostat (counts as heating while it reports heating).": "Opcional: el estado de calefacción de la caldera de gas (sensor binario), o un termostato (cuenta como calefacción mientras indique que calienta).",
    "Gas boiler hot water on-time": "Tiempo de agua caliente de la caldera de gas",
    "Gas boiler heating on-time": "Tiempo de calefacción de la caldera de gas",
})
IT.update({
    "Gas boiler: hot water active": "Caldaia a gas: acqua calda attiva",
    "Optional: the gas boiler's hot-water status (e.g. OpenTherm). With this and/or the heating status, gas is split per hour from what the boiler was doing instead of being estimated from the weather. A sensor adds up the hours; it is used once it has measured at least 7 days of a month.": "Facoltativo: lo stato acqua calda della caldaia a gas (ad es. OpenTherm). Con questo e/o lo stato riscaldamento, il gas viene ripartito ora per ora secondo ciò che faceva la caldaia, invece di essere stimato dal meteo. Un sensore somma le ore; viene usato non appena ha misurato almeno 7 giorni di un mese.",
    "Gas boiler: heating active": "Caldaia a gas: riscaldamento attivo",
    "Optional: the gas boiler's central-heating status (binary sensor), or a thermostat (counts as heating while it reports heating).": "Facoltativo: lo stato riscaldamento della caldaia a gas (sensore binario), oppure un termostato (conta come riscaldamento finché segnala che sta riscaldando).",
    "Gas boiler hot water on-time": "Tempo acqua calda caldaia a gas",
    "Gas boiler heating on-time": "Tempo riscaldamento caldaia a gas",
})

ES.update({
    "Gas used for": "Gas usado para",
    "Only hot water and cooking: for a home heated otherwise (e.g. a heat pump); all gas then counts as hot water and cooking. Otherwise heating and hot water are split per month from how gas follows the weather, or measured from the gas boiler's status below.": "Solo agua caliente y cocina: para una casa que se calienta de otra forma (p. ej. una bomba de calor); todo el gas cuenta entonces como agua caliente y cocina. Si no, calefacción y agua caliente se separan cada mes según cómo sigue el gas al tiempo, o se miden con el estado de la caldera de gas de abajo.",
    "Heating and hot water": "Calefacción y agua caliente",
    "Only hot water and cooking": "Solo agua caliente y cocina",
})
IT.update({
    "Gas used for": "Gas usato per",
    "Only hot water and cooking: for a home heated otherwise (e.g. a heat pump); all gas then counts as hot water and cooking. Otherwise heating and hot water are split per month from how gas follows the weather, or measured from the gas boiler's status below.": "Solo acqua calda e cucina: per una casa riscaldata in altro modo (ad es. una pompa di calore); tutto il gas conta allora come acqua calda e cucina. Altrimenti riscaldamento e acqua calda vengono separati ogni mese da come il gas segue il meteo, oppure misurati dallo stato della caldaia a gas qui sotto.",
    "Heating and hot water": "Riscaldamento e acqua calda",
    "Only hot water and cooking": "Solo acqua calda e cucina",
})

ES.update({
    "Open the most recent report by default": "Abrir por defecto el informe más reciente",
    "Off: clicking the sidebar item shows the overview of all months. On: it opens the most recent month's report "
    "directly; the overview stays reachable from within a report.":
        "Desactivado: al hacer clic en el elemento de la barra lateral se muestra el resumen de todos los meses. "
        "Activado: abre directamente el informe del mes más reciente; el resumen sigue siendo accesible desde un informe.",
})
IT.update({
    "Open the most recent report by default": "Apri di default il resoconto più recente",
    "Off: clicking the sidebar item shows the overview of all months. On: it opens the most recent month's report "
    "directly; the overview stays reachable from within a report.":
        "Disattivato: cliccando sulla voce della barra laterale si mostra il riepilogo di tutti i mesi. Attivato: "
        "apre direttamente il resoconto del mese più recente; il riepilogo resta raggiungibile da un resoconto.",
})

ES.update({
    "Home in Review is not set up.": "Home in Review no está configurado.",
    "Month must look like 2026-10.": "El mes debe tener la forma 2026-10.",
    "{month} has not started yet.": "{month} aún no ha empezado.",
    "A backfill is already running.": "Ya se están generando meses anteriores.",
})
IT.update({
    "Home in Review is not set up.": "Home in Review non è configurato.",
    "Month must look like 2026-10.": "Il mese deve avere la forma 2026-10.",
    "{month} has not started yet.": "{month} non è ancora iniziato.",
    "A backfill is already running.": "La generazione dei mesi precedenti è già in corso.",
})
