// script.js — Complete multilingual support WITH PROPER MARATHI/HINDI VOICE
document.addEventListener("DOMContentLoaded", () => {
  const POLL_INTERVAL = 1000;
  const WEATHER_POLL_MS = 2 * 60 * 1000;
  const API = {
    latest: "/api/latest-data",
    history: "/api/history",
    manual: "/api/manual-control",
    weather: "/api/weather"
  };

  // COMPLETE translation strings
  const STRINGS = {
    en: {
      appTitle: "🌱 Krushi-Veda",
      subtitle: "High-frequency telemetry · Auto irrigation",
      updatedEvery: "Updating every 1 s",
      mlNoteDefault: "Model confidence / note",
      waterNow: "Water Now",
      autoOn: "ON",
      autoOff: "OFF",
      rainYes: "Rain detected",
      rainNo: "No rain",
      rainUnknown: "Unknown",
      historyTitle: "Soil % (last 200 samples)",
      logTitle: "Activity Log",
      weatherAlertPrefix: "Weather alert:",
      controls: "Controls",
      toggleAuto: "Toggle Auto",
      fetch: "Fetch",
      mlSuggestion: "ML Suggestion",
      autoWatering: "Auto-watering",
      endpoints: "Endpoints",
      lblSoil: "Soil",
      lblTemp: "Temp",
      lblHum: "Humidity",
      lblRain: "Rain",
      weatherTitle: "Weather (select zone)",
      zone: "Zone",
      refresh: "Refresh",
      rainMm: "Rain (6h)",
      rainProb: "Rain %",
      updated: "Updated",
      dismiss: "Dismiss",
      waterRecommended: "Water recommended",
      noWatering: "No watering",
      voiceStatus: "Voice",
      speaking: "Speaking..."
    },
    hi: {
      appTitle: "🌱 कृषिवेदा",
      subtitle: "उच्च-आवृत्ति टेलीमेट्री · स्वचालित सिंचाई",
      updatedEvery: "हर १ सेकंड में अपडेट",
      mlNoteDefault: "मॉडल विश्वास / नोट",
      waterNow: "अभी पानी दें",
      autoOn: "चालू",
      autoOff: "बंद",
      rainYes: "बारिश का पता चला",
      rainNo: "कोई बारिश नहीं",
      rainUnknown: "अज्ञात",
      historyTitle: "मिट्टी % (अंतिम २०० नमूने)",
      logTitle: "गतिविधि लॉग",
      weatherAlertPrefix: "मौसम चेतावनी:",
      controls: "नियंत्रण",
      toggleAuto: "ऑटो टॉगल करें",
      fetch: "अभी लाएं",
      mlSuggestion: "एमएल सुझाव",
      autoWatering: "ऑटो-वॉटरिंग",
      endpoints: "एंडपॉइंट",
      lblSoil: "मिट्टी",
      lblTemp: "तापमान",
      lblHum: "आर्द्रता",
      lblRain: "बारिश",
      weatherTitle: "मौसम (क्षेत्र चुनें)",
      zone: "क्षेत्र",
      refresh: "ताज़ा करें",
      rainMm: "बारिश (६घं)",
      rainProb: "बारिश %",
      updated: "अपडेट किया",
      dismiss: "खारिज करें",
      waterRecommended: "पानी की सिफारिश",
      noWatering: "पानी की जरूरत नहीं",
      voiceStatus: "आवाज",
      speaking: "बोल रहा है..."
    },
    mr: {
      appTitle: "🌱 कृषिवेद ",
      subtitle: "उच्च-वारंवारता टेलीमेट्री · स्वयंचलित सिंचन",
      updatedEvery: "प्रत्येक १ सेकंदात अपडेट",
      mlNoteDefault: "मॉडेल विश्वास / टीप",
      waterNow: "आता पाणी द्या",
      autoOn: "चालू",
      autoOff: "बंद",
      rainYes: "पाऊस आढळला",
      rainNo: "पाऊस नाही",
      rainUnknown: "अज्ञात",
      historyTitle: "माती % (शेवटचे २०० नमुने)",
      logTitle: "क्रियाकलाप लॉग",
      weatherAlertPrefix: "हवामान इशारा:",
      controls: "नियंत्रणे",
      toggleAuto: "ऑटो टॉगल करा",
      fetch: "आता आणा",
      mlSuggestion: "एमएल सूचना",
      autoWatering: "ऑटो-वॉटरिंग",
      endpoints: "एंडपॉइंट",
      lblSoil: "माती",
      lblTemp: "तापमान",
      lblHum: "आर्द्रता",
      lblRain: "पाऊस",
      weatherTitle: "हवामान (झोन निवडा)",
      zone: "झोन",
      refresh: "रिफ्रेश करा",
      rainMm: "पाऊस (६ता)",
      rainProb: "पाऊस %",
      updated: "अपडेट केले",
      dismiss: "डिसमिस करा",
      waterRecommended: "पाणी देण्याची शिफारस",
      noWatering: "पाणी देण्याची गरज नाही",
      voiceStatus: "आवाज",
      speaking: "बोलत आहे..."
    }
  };

  /* =======================
     NUMBER TO WORDS CONVERSION FOR MARATHI/HINDI
  ======================= */
  const numberToWordsHindi = (num) => {
    if (num === 0) return "शून्य";
    
    const ones = ["", "एक", "दो", "तीन", "चार", "पांच", "छह", "सात", "आठ", "नौ"];
    const tens = ["", "", "बीस", "तीस", "चालीस", "पचास", "साठ", "सत्तर", "अस्सी", "नब्बे"];
    const teens = ["दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस"];
    
    if (num < 10) return ones[num];
    if (num >= 10 && num < 20) return teens[num - 10];
    if (num >= 20 && num < 100) {
      const ten = Math.floor(num / 10);
      const one = num % 10;
      return tens[ten] + (one > 0 ? " " + ones[one] : "");
    }
    if (num >= 100) {
      const hundred = Math.floor(num / 100);
      const remainder = num % 100;
      let result = ones[hundred] + " सौ";
      if (remainder > 0) {
        result += " " + numberToWordsHindi(remainder);
      }
      return result;
    }
    return num.toString();
  };

  const numberToWordsMarathi = (num) => {
    if (num === 0) return "शून्य";
    
    const ones = ["", "एक", "दोन", "तीन", "चार", "पाच", "सहा", "सात", "आठ", "नऊ"];
    const tens = ["", "", "वीस", "तीस", "चाळीस", "पन्नास", "साठ", "सत्तर", "ऐंशी", "नव्वद"];
    const teens = ["दहा", "अकरा", "बारा", "तेरा", "चौदा", "पंधरा", "सोळा", "सतरा", "अठरा", "एकोणीस"];
    
    if (num < 10) return ones[num];
    if (num >= 10 && num < 20) return teens[num - 10];
    if (num >= 20 && num < 100) {
      const ten = Math.floor(num / 10);
      const one = num % 10;
      return tens[ten] + (one > 0 ? " " + ones[one] : "");
    }
    if (num >= 100) {
      const hundred = Math.floor(num / 100);
      const remainder = num % 100;
      let result = ones[hundred] + " शे";
      if (remainder > 0) {
        result += " " + numberToWordsMarathi(remainder);
      }
      return result;
    }
    return num.toString();
  };

  const convertNumberToWords = (value, lang) => {
    if (value === null || value === undefined) return "";
    
    // Handle decimal numbers
    const numStr = String(value);
    if (numStr.includes('.')) {
      const parts = numStr.split('.');
      const intPart = parseInt(parts[0]);
      const decPart = parseInt(parts[1]);
      
      if (lang === 'hi') {
        const intWords = numberToWordsHindi(intPart);
        const decWords = numberToWordsHindi(decPart);
        return intWords + " दशमलव " + decWords;
      } else if (lang === 'mr') {
        const intWords = numberToWordsMarathi(intPart);
        const decWords = numberToWordsMarathi(decPart);
        return intWords + " दशा " + decWords;
      }
    } else {
      const intValue = parseInt(value);
      if (lang === 'hi') {
        return numberToWordsHindi(intValue);
      } else if (lang === 'mr') {
        return numberToWordsMarathi(intValue);
      }
    }
    
    return String(value);
  };

  /* =======================
     ACTIVITY LOG (FIXED - SINGLE DEFINITION)
  ======================= */
  function addLog(msg) {
    const t = new Date().toLocaleTimeString();
    const line = `[${t}] ${msg}`;

    // Save to localStorage for logs.html
    let logs = JSON.parse(localStorage.getItem("activity_log") || "[]");
    logs.unshift(line);
    logs = logs.slice(0, 300);
    localStorage.setItem("activity_log", JSON.stringify(logs));

    // Also log to console
    console.log(line);
  }

  // Number conversion for Hindi/Marathi (for display only)
  const numberMaps = {
    hi: {'0':'०','1':'१','2':'२','3':'३','4':'४','5':'५','6':'६','7':'७','8':'८','9':'९'},
    mr: {'0':'०','1':'१','2':'२','3':'३','4':'४','5':'५','6':'६','7':'७','8':'८','9':'९'}
  };

  function convertNumber(num, targetLang) {
    if (targetLang === 'en' || !num) return String(num);
    const str = String(num);
    if (!numberMaps[targetLang]) return str;
    return str.split('').map(char => numberMaps[targetLang][char] || char).join('');
  }

  function formatValue(value, unit, targetLang) {
    if (value === null || value === undefined || value === '--') return '--';
    const numStr = convertNumber(value, targetLang);
    return numStr + ' ' + unit;
  }

  let lang = localStorage.getItem("dash_lang") || "en";
  let autoWatering = true;
  let lastData = null;
  let lastWeatherPayload = null;
  let selectedZone = null;

  // DOM refs
  const el = {
    appTitle: document.getElementById("appTitle"),
    subtitle: document.querySelector(".subtitle"),
    updatedEvery: document.getElementById("updatedEvery"),
    historyTitle: document.getElementById("historyTitle"),
    soil: document.getElementById("soil"),
    temp: document.getElementById("temp"),
    hum: document.getElementById("hum"),
    soilTime: document.getElementById("soilTime"),
    tempTime: document.getElementById("tempTime"),
    humTime: document.getElementById("humTime"),
    rain: document.getElementById("rain"),
    rainNote: document.getElementById("rainNote"),
    mlSuggestion: document.getElementById("mlSuggestion"),
    decisionNote: document.getElementById("decisionNote"),
    waterNow: document.getElementById("waterNow"),
    toggleAuto: document.getElementById("toggleAuto"),
    fetchNow: document.getElementById("fetchNow"),
    voiceStatusBtn: document.getElementById("voiceStatusBtn"),
    autoWaterStatus: document.getElementById("autoWaterStatus"),
    langSel: document.getElementById("langSel"),
    lblSoil: document.getElementById("lblSoil"),
    lblTemp: document.getElementById("lblTemp"),
    lblHum: document.getElementById("lblHum"),
    lblRain: document.getElementById("lblRain"),
    lblML: document.getElementById("lblML"),
    zoneSelect: document.getElementById("zoneSelect"),
    btnRefreshWeather: document.getElementById("btn-refresh-weather"),
    wRain: document.getElementById("w-rain"),
    wProb: document.getElementById("w-prob"),
    wTemp: document.getElementById("w-temp"),
    wHum: document.getElementById("w-hum"),
    wUpdated: document.getElementById("w-updated"),
    weatherBanner: document.getElementById("weather-banner"),
    weatherBannerText: document.getElementById("weather-banner-text"),
    weatherBannerClose: document.getElementById("weather-banner-close")
  };

  function renderStatic() {
    const s = STRINGS[lang] || STRINGS.en;
    if (el.appTitle) el.appTitle.textContent = s.appTitle;
    if (el.subtitle) el.subtitle.textContent = s.subtitle;
    if (el.updatedEvery) el.updatedEvery.textContent = s.updatedEvery;
    if (el.historyTitle) el.historyTitle.textContent = s.historyTitle;
    if (el.decisionNote) el.decisionNote.textContent = s.mlNoteDefault;
    if (el.autoWaterStatus) el.autoWaterStatus.textContent = `${s.autoWatering}: ${autoWatering ? s.autoOn : s.autoOff}`;
    if (el.waterNow) el.waterNow.textContent = `💧 ${s.waterNow}`;
    if (el.toggleAuto) el.toggleAuto.textContent = s.toggleAuto;
    if (el.fetchNow) el.fetchNow.textContent = s.fetch;
    if (el.voiceStatusBtn) el.voiceStatusBtn.textContent = `🔊 ${s.voiceStatus}`;
    if (el.lblSoil) el.lblSoil.textContent = s.lblSoil;
    if (el.lblTemp) el.lblTemp.textContent = s.lblTemp;
    if (el.lblHum) el.lblHum.textContent = s.lblHum;
    if (el.lblRain) el.lblRain.textContent = s.lblRain;
    if (el.lblML) el.lblML.textContent = s.mlSuggestion;
    if (el.btnRefreshWeather) el.btnRefreshWeather.textContent = s.refresh;
    if (el.weatherBannerClose) el.weatherBannerClose.textContent = s.dismiss;
    
    // Update chart label
    if (chart && chart.data && chart.data.datasets[0]) {
      chart.data.datasets[0].label = s.historyTitle.split('(')[0].trim();
      chart.update('none');
    }
  }

  if (el.langSel) {
    el.langSel.value = lang;
    el.langSel.addEventListener("change", (e) => {
      lang = e.target.value;
      localStorage.setItem("dash_lang", lang);
      renderStatic();
      if (lastData) updateUI(lastData, false, false);
      addLog(`Language changed to ${lang}`);
    });
  }

  // Chart
  const ctx = (document.getElementById("historyChart") || {}).getContext?.("2d");
  const chart = new Chart(ctx, {
    type: "line",
    data: { 
      labels: [], 
      datasets: [{ 
        label: "Soil %", 
        data: [], 
        tension: 0.25, 
        borderColor: "#06b6d4", 
        backgroundColor: "rgba(6,182,212,0.08)", 
        fill: true, 
        pointRadius: 0 
      }] 
    },
    options: {
      responsive: true, 
      maintainAspectRatio: false, 
      animation: false,
      scales: { 
        x: { display: false }, 
        y: { 
          beginAtZero: true, 
          max: 100, 
          ticks: { callback: v => `${v}%` } 
        } 
      },
      plugins: { legend: { display: true } }
    }
  });
  
  function pushHistory(timeLabel, soil) {
    if (!chart) return;
    chart.data.labels.push(timeLabel);
    chart.data.datasets[0].data.push(soil);
    if (chart.data.labels.length > 200) {
      chart.data.labels.shift();
      chart.data.datasets[0].data.shift();
    }
    chart.update("none");
  }

  // Controls
  if (el.toggleAuto) el.toggleAuto.addEventListener("click", () => {
    autoWatering = !autoWatering;
    renderStatic();
    addLog(`Auto-watering ${autoWatering ? "enabled" : "disabled"}`);
  });
  if (el.fetchNow) el.fetchNow.addEventListener("click", () => { addLog("Manual fetch"); fetchAndUpdate(); });
  if (el.waterNow) el.waterNow.addEventListener("click", () => { addLog("Manual water"); triggerWater("start"); });

  async function triggerWater(action = "start") {
    try {
      const res = await fetch(API.manual, { 
        method: "POST", 
        headers: { "Content-Type": "application/json" }, 
        body: JSON.stringify({ action, duration: 10 }) 
      });
      if (!res.ok) {
        const j = await res.json().catch(() => ({}));
        addLog(`Manual control error: ${j.error || JSON.stringify(j)}`);
        return;
      }
      const j = await res.json();
      addLog(`Manual control: ${j.status || "OK"}`);
    } catch (err) {
      addLog("Manual control failed — network error");
    }
  }

  // Weather functions
  function populateZoneSelect(zonesObj) {
    if (!el.zoneSelect) return;
    el.zoneSelect.innerHTML = "";
    const zoneIds = Object.keys(zonesObj || {});
    if (zoneIds.length === 0) {
      const opt = document.createElement("option"); 
      opt.value=""; 
      opt.textContent = "No zones"; 
      el.zoneSelect.appendChild(opt);
      selectedZone = null;
      return;
    }
    zoneIds.forEach((z, idx) => {
      const opt = document.createElement("option"); 
      opt.value = z; 
      opt.textContent = z;
      el.zoneSelect.appendChild(opt);
      if (idx===0) selectedZone = z;
    });
    el.zoneSelect.value = selectedZone;
    el.zoneSelect.addEventListener("change", (e) => {
      selectedZone = e.target.value;
      renderSelectedZone();
    });
  }

  function renderSelectedZone() {
    if (!lastWeatherPayload) return;
    const zones = lastWeatherPayload.zones || {};
    const z = zones[selectedZone] || {};
    const rain_mm = z.rain_mm ?? z.precipitation ?? "";
    const prob = z.rain_probability ?? z.pop ?? "";
    const temp = z.temp ?? "";
    const hum = z.humidity ?? "";
    const updated = z.last_updated ?? "";
    
    const s = STRINGS[lang] || STRINGS.en;
    
    if (el.wRain) el.wRain.textContent = rain_mm === "" ? "-" : convertNumber(rain_mm, lang);
    if (el.wProb) el.wProb.textContent = prob === "" ? "-" : convertNumber(prob, lang);
    if (el.wTemp) el.wTemp.textContent = temp === "" ? "-" : convertNumber(temp, lang);
    if (el.wHum) el.wHum.textContent = hum === "" ? "-" : convertNumber(hum, lang);
    if (el.wUpdated) el.wUpdated.textContent = s.updated + ": " + (updated || "-");
    
    const pnum = Number(prob || 0); 
    const rnum = Number(rain_mm || 0);
    if (pnum >= 50 || rnum >= 1.0) {
      showWeatherBanner(`${s.weatherAlertPrefix} ${selectedZone} ${convertNumber(rnum, lang)}mm (${convertNumber(pnum, lang)}%)`);
    } else {
      hideWeatherBanner();
    }
  }

  function showWeatherBanner(text) {
    if (!el.weatherBanner) return;
    el.weatherBannerText.textContent = text;
    el.weatherBanner.classList.remove("hidden");
  }
  
  function hideWeatherBanner() {
    if (!el.weatherBanner) return;
    el.weatherBanner.classList.add("hidden");
  }
  
  if (el.weatherBannerClose) el.weatherBannerClose.addEventListener("click", () => hideWeatherBanner());
  if (el.btnRefreshWeather) el.btnRefreshWeather.addEventListener("click", () => { 
    addLog("Refreshing weather"); 
    fetchAndRenderWeather(); 
  });

  async function fetchAndUpdate() {
    try {
      const r1 = await fetch(API.latest, { cache: "no-store" }).catch(()=>null);

      if (r1 && r1.ok) {
        const j = await r1.json().catch(()=>({}));
        if (j.status === "success" && j.data) {
          const d = j.data;
          const soilVal = parseFloat(d.soil_moisture) || 0;
          const wateredFlag = Number(d.watered || 0);
          const mapped = {
            soil: soilVal,
            temp: parseFloat(d.temperature) || 0,
            hum: parseFloat(d.humidity) || 0,
            rain: d.rain ?? 0,
            timestamp: d.timestamp || new Date().toISOString(),
            ml_suggest: wateredFlag === 1 ? "yes" : (soilVal < 30 ? "yes" : "no"),
            ml_note: `Last reading at ${d.timestamp || new Date().toISOString()}`,
            watered: wateredFlag,
            pump_duration: Number(d.pump_duration || 0)
          };
          updateUI(mapped, false, true);
        }
      } else {
        addLog("Backend unreachable — using simulator");
        updateUI(localSim.now(), true, false);
      }
    } catch (err) {
      addLog("Fetch error: " + err.message);
    }
  }

  async function fetchAndRenderWeather() {
    try {
      const res = await fetch(API.weather, { cache: "no-store" });
      if (!res.ok) throw new Error("weather fetch failed");
      const j = await res.json().catch(()=>({}));
      const payload = j.data || {};
      lastWeatherPayload = payload;
      
      if (el.zoneSelect && (!el.zoneSelect.options || el.zoneSelect.options.length === 0)) {
        populateZoneSelect(payload.zones || {});
      }
      renderSelectedZone();
      addLog("Weather updated");
    } catch (e) {
      addLog("Weather fetch failed: " + e.message);
    }
  }

  function updateUI(data, simulated=false, triggerActions=true) {
    lastData = data;
    const s = STRINGS[lang] || STRINGS.en;
    
    // Update values with number conversion
    if (el.soil) el.soil.textContent = formatValue(data.soil, '%', lang);
    if (el.temp) el.temp.textContent = formatValue(data.temp, '°C', lang);
    if (el.hum) el.hum.textContent = formatValue(data.hum, '%', lang);
    
    const ts = data.timestamp ? new Date(data.timestamp).toLocaleString() : new Date().toLocaleString();
    if (el.soilTime) el.soilTime.textContent = ts;
    if (el.tempTime) el.tempTime.textContent = ts;
    if (el.humTime) el.humTime.textContent = ts;

    // Rain
    if (el.rain) {
      if (data.rain == 1 || data.rain === "1") { 
        el.rain.textContent = s.rainYes; 
        el.rain.style.color = "#2563eb"; 
      } else if (data.rain == 0 || data.rain === "0") { 
        el.rain.textContent = s.rainNo; 
        el.rain.style.color = "#64748b"; 
      } else { 
        el.rain.textContent = s.rainUnknown; 
        el.rain.style.color = "#9ca3af"; 
      }
    }
    if (el.rainNote) el.rainNote.textContent = s.mlNoteDefault;

    // ML suggestion
    const sug = data.ml_suggest ?? null;
    if (el.mlSuggestion) {
      if (sug === "yes") { 
        el.mlSuggestion.textContent = s.waterRecommended; 
        el.mlSuggestion.style.color = "#065f46"; 
      } else if (sug === "no") { 
        el.mlSuggestion.textContent = s.noWatering; 
        el.mlSuggestion.style.color = "#475569"; 
      } else { 
        el.mlSuggestion.textContent = "--"; 
        el.mlSuggestion.style.color = "#9ca3af"; 
      }
    }
    
    if (el.decisionNote) el.decisionNote.textContent = simulated ? "(simulated)" : (data.ml_note || s.mlNoteDefault);
    if (el.autoWaterStatus) el.autoWaterStatus.textContent = `${s.autoWatering}: ${autoWatering ? s.autoOn : s.autoOff}`;

    // Chart
    pushHistory(new Date(ts).toLocaleTimeString(), Number(data.soil ?? 0));

    // Auto-watering
    if (triggerActions && autoWatering) {
      const should = data.watered === 1 ? false : (Number(data.soil) < 30);
      if (should) {
        addLog("Auto: low soil — triggering water");
        triggerWater("start");
      }
      if (data.watered === 1) addLog(`Pump started (${convertNumber(data.pump_duration || 0, lang)}s)`);
    }

    if (triggerActions) addLog(simulated ? `Simulated: soil ${convertNumber(data.soil, lang)}%` : "New data received");
  }

  // Simulator
  const localSim = {
    now: function () {
      const soil = Math.round(10 + Math.random() * 80);
      const temp = Math.round(18 + Math.random() * 20);
      const hum = Math.round(30 + Math.random() * 60);
      const rain = Math.random() > 0.85 ? 1 : 0;
      const ml = soil < 30 && rain === 0 ? "yes" : "no";
      return { 
        soil, temp, hum, rain, 
        timestamp: new Date().toISOString(), 
        ml_suggest: ml, 
        ml_note: "local-sim", 
        watered: (soil < 30 && rain === 0) ? 1 : 0, 
        pump_duration: (soil < 30 && rain === 0) ? 8 : 0 
      };
    }
  };

  // =====================================================
  // TEXT-TO-SPEECH VOICE STATUS BUTTON (IMPROVED MARATHI/HINDI SUPPORT)
  // =====================================================
  
  // Global variable to track available voices
  let availableVoices = [];
  
  // Load voices when they become available
  function loadVoices() {
    availableVoices = window.speechSynthesis.getVoices();
    console.log(`Available voices (${availableVoices.length}):`, 
      availableVoices.map(v => `${v.name} (${v.lang})`));
    
    // Check for Marathi and Hindi voices
    const marathiVoices = availableVoices.filter(v => v.lang.startsWith('mr'));
    const hindiVoices = availableVoices.filter(v => v.lang.startsWith('hi'));
    
    console.log(`Marathi voices: ${marathiVoices.length}`, marathiVoices.map(v => v.name));
    console.log(`Hindi voices: ${hindiVoices.length}`, hindiVoices.map(v => v.name));
  }
  
  if ('speechSynthesis' in window) {
    // Load voices immediately
    loadVoices();
    
    // Also reload when voices change (some browsers load voices async)
    if (window.speechSynthesis.onvoiceschanged !== undefined) {
      window.speechSynthesis.onvoiceschanged = loadVoices;
    }
  }

  function speakStatus() {
    if (!('speechSynthesis' in window)) {
      addLog("Text-to-speech not supported");
      alert("Text-to-speech is not supported in your browser");
      return;
    }

    // Make sure voices are loaded
    if (availableVoices.length === 0) {
      availableVoices = window.speechSynthesis.getVoices();
    }

    // Ask user to select language for voice
    const voiceLang = prompt(
      "Select language for voice / भाषा चुनें / भाषा निवडा:\n\n" +
      "1 - English\n" +
      "2 - हिन्दी (Hindi)\n" +
      "3 - मराठी (Marathi)\n\n" +
      "Enter 1, 2, or 3:"
    );

    if (!voiceLang) {
      addLog("Voice cancelled by user");
      return;
    }

    let selectedLang = 'en';
    if (voiceLang === '2' || voiceLang.toLowerCase() === 'hindi' || voiceLang.toLowerCase() === 'hi') {
      selectedLang = 'hi';
    } else if (voiceLang === '3' || voiceLang.toLowerCase() === 'marathi' || voiceLang.toLowerCase() === 'mr') {
      selectedLang = 'mr';
    }

    const s = STRINGS[selectedLang] || STRINGS.en;

    if (!lastData) {
      const noDataMsg = selectedLang === 'hi' ? "अभी तक कोई डेटा उपलब्ध नहीं है" : 
                        selectedLang === 'mr' ? "अद्याप कोणताही डेटा उपलब्ध नाही" :
                        "No data available yet";
      
      const msg = new SpeechSynthesisUtterance(noDataMsg);
      msg.lang = selectedLang === 'hi' ? 'hi-IN' : (selectedLang === 'mr' ? 'mr-IN' : 'en-US');
      
      // Try to set a voice
      const voice = findBestVoice(selectedLang);
      if (voice) {
        msg.voice = voice;
        addLog(`Using voice: ${voice.name} (${voice.lang})`);
      }
      
      window.speechSynthesis.cancel();
      setTimeout(() => {
        window.speechSynthesis.speak(msg);
        addLog("Voice: No data available");
      }, 100);
      return;
    }

    // Convert numbers to words for proper pronunciation
    const soilValue = Math.round(lastData.soil || 0);
    const tempValue = Math.round(lastData.temp || 0);
    const humValue = Math.round(lastData.hum || 0);
    
    let statusText = "";

    if (selectedLang === 'en') {
      statusText = `Current irrigation status. `;
      statusText += `Soil moisture is ${soilValue} percent. `;
      statusText += `Temperature is ${tempValue} degrees celsius. `;
      statusText += `Humidity is ${humValue} percent. `;
      
      if (lastData.rain == 1) {
        statusText += `Rain is detected. `;
      }
      
      if (lastData.ml_suggest === "yes") {
        statusText += `System recommends watering. `;
      } else if (lastData.ml_suggest === "no") {
        statusText += `No watering needed at this time. `;
      }
      
      statusText += `Auto watering is ${autoWatering ? "enabled" : "disabled"}.`;
      
    } else if (selectedLang === 'hi') {
      const soilWords = convertNumberToWords(soilValue, 'hi');
      const tempWords = convertNumberToWords(tempValue, 'hi');
      const humWords = convertNumberToWords(humValue, 'hi');
      
      statusText = `वर्तमान सिंचाई स्थिति। `;
      statusText += `मिट्टी की नमी ${soilWords} प्रतिशत है। `;
      statusText += `तापमान ${tempWords} डिग्री सेल्सियस है। `;
      statusText += `आर्द्रता ${humWords} प्रतिशत है। `;
      
      if (lastData.rain == 1) {
        statusText += `बारिश का पता चला है। `;
      }
      
      if (lastData.ml_suggest === "yes") {
        statusText += `सिस्टम पानी देने की सिफारिश करता है। `;
      } else if (lastData.ml_suggest === "no") {
        statusText += `इस समय पानी की आवश्यकता नहीं है। `;
      }
      
      statusText += `स्वचालित सिंचाई ${autoWatering ? "सक्रिय" : "निष्क्रिय"} है।`;
      
    } else if (selectedLang === 'mr') {
      const soilWords = convertNumberToWords(soilValue, 'mr');
      const tempWords = convertNumberToWords(tempValue, 'mr');
      const humWords = convertNumberToWords(humValue, 'mr');
      
      statusText = `सध्याची सिंचन स्थिती। `;
      statusText += `मातीची ओलावा ${soilWords} टक्के आहे। `;
      statusText += `तापमान ${tempWords} डिग्री सेल्सियस आहे। `;
      statusText += `आर्द्रता ${humWords} टक्के आहे। `;
      
      if (lastData.rain == 1) {
        statusText += `पाऊस आढळला आहे। `;
      }
      
      if (lastData.ml_suggest === "yes") {
        statusText += `सिस्टम पाणी देण्याची शिफारस करते। `;
      } else if (lastData.ml_suggest === "no") {
        statusText += `या वेळी पाणी देण्याची गरज नाही। `;
      }
      
      statusText += `स्वयंचलित पाणी देणे ${autoWatering ? "सक्रिय" : "निष्क्रिय"} आहे।`;
    }

    console.log("Text to speak:", statusText);
    addLog(`Preparing to speak in ${selectedLang}: ${statusText.substring(0, 50)}...`);

    const msg = new SpeechSynthesisUtterance(statusText);
    
    // Set language code
    let voiceCode = 'en-US';
    if (selectedLang === 'hi') {
      voiceCode = 'hi-IN';
    } else if (selectedLang === 'mr') {
      voiceCode = 'mr-IN';
    }
    msg.lang = voiceCode;
    
    // Find and set the best available voice
    const voice = findBestVoice(selectedLang);
    if (voice) {
      msg.voice = voice;
      addLog(`Using voice: ${voice.name} (${voice.lang})`);
    } else {
      addLog(`No specific voice found for ${selectedLang}, using default with lang code ${voiceCode}`);
    }
    
    msg.rate = 0.85; // Slower for better pronunciation
    msg.pitch = 1.0;
    msg.volume = 1.0;
    
    // Visual feedback on button
    if (el.voiceStatusBtn) {
      el.voiceStatusBtn.textContent = `🔊 ${s.speaking}`;
      el.voiceStatusBtn.disabled = true;
    }
    
    // Event handlers
    msg.onstart = () => {
      console.log("Speech started");
      addLog(`🔊 Started speaking in ${selectedLang}`);
    };
    
    msg.onend = () => {
      console.log("Speech ended");
      addLog("🔊 Speech completed");
      if (el.voiceStatusBtn) {
        const currentS = STRINGS[lang] || STRINGS.en;
        el.voiceStatusBtn.textContent = `🔊 ${currentS.voiceStatus}`;
        el.voiceStatusBtn.disabled = false;
      }
    };
    
    msg.onerror = (e) => {
      console.error("Speech error:", e);
      addLog(`Voice error: ${e.error} - ${e.message || 'Unknown error'}`);
      if (el.voiceStatusBtn) {
        const currentS = STRINGS[lang] || STRINGS.en;
        el.voiceStatusBtn.textContent = `🔊 ${currentS.voiceStatus}`;
        el.voiceStatusBtn.disabled = false;
      }
      
      // Provide helpful error message
      if (e.error === 'not-allowed') {
        alert("Speech synthesis not allowed. Please interact with the page first.");
      } else if (e.error === 'network') {
        alert("Network error. Speech synthesis requires internet connection.");
      }
    };
    
    // Cancel any ongoing speech before starting new one
    window.speechSynthesis.cancel();
    
    // Small delay to ensure cancellation is complete
    setTimeout(() => {
      console.log("Speaking now...");
      window.speechSynthesis.speak(msg);
    }, 100);
  }
  
  // Helper function to find the best voice for the selected language
  function findBestVoice(selectedLang) {
    if (availableVoices.length === 0) {
      availableVoices = window.speechSynthesis.getVoices();
    }
    
    let selectedVoice = null;
    
    if (selectedLang === 'mr') {
      // Try to find Marathi voice (mr-IN)
      selectedVoice = availableVoices.find(v => v.lang === 'mr-IN');
      
      if (!selectedVoice) {
        // Try any Marathi voice
        selectedVoice = availableVoices.find(v => v.lang.startsWith('mr'));
      }
      
      if (!selectedVoice) {
        // Fallback to Hindi for Marathi
        addLog("Marathi voice not found, using Hindi voice as fallback");
        selectedVoice = availableVoices.find(v => v.lang === 'hi-IN' || v.lang.startsWith('hi'));
      }
      
      if (!selectedVoice) {
        // Last resort: try to find any Indian English voice
        selectedVoice = availableVoices.find(v => v.lang === 'en-IN');
      }
      
    } else if (selectedLang === 'hi') {
      // Try to find Hindi voice (hi-IN)
      selectedVoice = availableVoices.find(v => v.lang === 'hi-IN');
      
      if (!selectedVoice) {
        // Try any Hindi voice
        selectedVoice = availableVoices.find(v => v.lang.startsWith('hi'));
      }
      
    } else {
      // English
      selectedVoice = availableVoices.find(v => v.lang === 'en-US');
      
      if (!selectedVoice) {
        selectedVoice = availableVoices.find(v => v.lang.startsWith('en'));
      }
    }
    
    return selectedVoice;
  }

  // Voice Status Button Event Listener
  if (el.voiceStatusBtn) {
    el.voiceStatusBtn.addEventListener("click", () => {
      speakStatus();
    });
  }

  // Initialize
  renderStatic();
  fetchAndUpdate();
  fetchAndRenderWeather();
  setInterval(fetchAndUpdate, POLL_INTERVAL);
  setInterval(fetchAndRenderWeather, WEATHER_POLL_MS);
  addLog("🌱 Dashboard initialized - Voice feedback enabled");
});