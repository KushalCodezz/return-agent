<div align="center">

<!-- ═══════════════════════════════════════════════════════ -->
<!--                   HERO BANNER SVG                      -->
<!-- ═══════════════════════════════════════════════════════ -->

<svg width="900" height="200" viewBox="0 0 900 200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="heroBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%"   stop-color="#0f0f1a"/>
      <stop offset="50%"  stop-color="#1a1a2e"/>
      <stop offset="100%" stop-color="#16213e"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%"   stop-color="#7c3aed"/>
      <stop offset="50%"  stop-color="#a855f7"/>
      <stop offset="100%" stop-color="#06b6d4"/>
    </linearGradient>
    <filter id="glow">
      <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
      <feMerge><feMergeNode in="coloredBlur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <!-- Animated pulse ring -->
    <radialGradient id="pulseGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%"   stop-color="#7c3aed" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#7c3aed" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- Background -->
  <rect width="900" height="200" rx="16" fill="url(#heroBg)"/>

  <!-- Animated grid lines -->
  <g opacity="0.07" stroke="#7c3aed" stroke-width="0.5">
    <line x1="0" y1="40"  x2="900" y2="40"/>
    <line x1="0" y1="80"  x2="900" y2="80"/>
    <line x1="0" y1="120" x2="900" y2="120"/>
    <line x1="0" y1="160" x2="900" y2="160"/>
    <line x1="100" y1="0" x2="100" y2="200"/>
    <line x1="200" y1="0" x2="200" y2="200"/>
    <line x1="300" y1="0" x2="300" y2="200"/>
    <line x1="600" y1="0" x2="600" y2="200"/>
    <line x1="700" y1="0" x2="700" y2="200"/>
    <line x1="800" y1="0" x2="800" y2="200"/>
  </g>

  <!-- Pulsing orbs -->
  <circle cx="80" cy="100" r="60" fill="url(#pulseGrad)">
    <animate attributeName="r" values="40;70;40" dur="3s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.3;0.6;0.3" dur="3s" repeatCount="indefinite"/>
  </circle>
  <circle cx="820" cy="100" r="50" fill="url(#pulseGrad)">
    <animate attributeName="r" values="30;60;30" dur="4s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.2;0.5;0.2" dur="4s" repeatCount="indefinite"/>
  </circle>

  <!-- Bot icon -->
  <g transform="translate(60,60)" filter="url(#glow)">
    <rect x="0" y="8" width="40" height="36" rx="6" fill="#7c3aed" opacity="0.9"/>
    <circle cx="20" cy="4" r="4" fill="#a855f7"/>
    <line x1="20" y1="8" x2="20" y2="4" stroke="#a855f7" stroke-width="2"/>
    <circle cx="11" cy="22" r="4" fill="#0f0f1a"/>
    <circle cx="29" cy="22" r="4" fill="#0f0f1a"/>
    <circle cx="12" cy="22" r="2" fill="#06b6d4">
      <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="30" cy="22" r="2" fill="#06b6d4">
      <animate attributeName="opacity" values="1;0.3;1" dur="2.5s" repeatCount="indefinite"/>
    </circle>
    <rect x="7" y="32" width="26" height="4" rx="2" fill="#0f0f1a" opacity="0.6"/>
    <rect x="9" y="33" width="6" height="2" rx="1" fill="#10b981">
      <animate attributeName="width" values="6;14;6" dur="1.5s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Title -->
  <text x="450" y="85" font-family="Segoe UI, Arial, sans-serif"
        font-size="38" font-weight="900" text-anchor="middle"
        fill="url(#titleGrad)" filter="url(#glow)">
    Return Automation Agent
  </text>

  <!-- Subtitle -->
  <text x="450" y="118" font-family="Segoe UI, Arial, sans-serif"
        font-size="15" text-anchor="middle" fill="#94a3b8">
    Multi-platform · Excel-driven · Bot-safe · Production-grade
  </text>

  <!-- Badges row -->
  <g transform="translate(220,140)">
    <!-- Amazon badge -->
    <rect x="0" y="0" width="90" height="26" rx="13" fill="#ff9900" opacity="0.15"/>
    <rect x="0" y="0" width="90" height="26" rx="13" fill="none" stroke="#ff9900" stroke-width="1"/>
    <text x="45" y="17" font-family="Arial" font-size="11" text-anchor="middle" fill="#ff9900" font-weight="bold">Amazon India</text>

    <!-- Flipkart badge -->
    <rect x="100" y="0" width="80" height="26" rx="13" fill="#2874f0" opacity="0.15"/>
    <rect x="100" y="0" width="80" height="26" rx="13" fill="none" stroke="#2874f0" stroke-width="1"/>
    <text x="140" y="17" font-family="Arial" font-size="11" text-anchor="middle" fill="#2874f0" font-weight="bold">Flipkart</text>

    <!-- Python badge -->
    <rect x="190" y="0" width="75" height="26" rx="13" fill="#3776ab" opacity="0.15"/>
    <rect x="190" y="0" width="75" height="26" rx="13" fill="none" stroke="#3776ab" stroke-width="1"/>
    <text x="227" y="17" font-family="Arial" font-size="11" text-anchor="middle" fill="#3776ab" font-weight="bold">Python 3.11</text>

    <!-- Tests badge -->
    <rect x="275" y="0" width="95" height="26" rx="13" fill="#10b981" opacity="0.15"/>
    <rect x="275" y="0" width="95" height="26" rx="13" fill="none" stroke="#10b981" stroke-width="1"/>
    <text x="322" y="17" font-family="Arial" font-size="11" text-anchor="middle" fill="#10b981" font-weight="bold">36 Tests ✓</text>

    <!-- Security badge -->
    <rect x="380" y="0" width="80" height="26" rx="13" fill="#7c3aed" opacity="0.15"/>
    <rect x="380" y="0" width="80" height="26" rx="13" fill="none" stroke="#7c3aed" stroke-width="1"/>
    <text x="420" y="17" font-family="Arial" font-size="11" text-anchor="middle" fill="#a855f7" font-weight="bold">AES Vault</text>
  </g>
</svg>

</div>

<br/>

---

## ⚡ What This Does

> **One command. Thousands of returns. Zero manual effort.**

The Return Automation Agent opens a real browser, logs into Amazon India and Flipkart on your behalf, navigates to each order, places the return for every SKU, captures the Return ID and refund amount, and writes it all back into your Excel file — row by row, in real time.

---

<!-- ═══════════════════════════════════════════════════════ -->
<!--                  FLOW DIAGRAM SVG                      -->
<!-- ═══════════════════════════════════════════════════════ -->

<div align="center">

<svg width="860" height="520" viewBox="0 0 860 520" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="flowBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%"  stop-color="#0f0f1a"/>
      <stop offset="100%" stop-color="#1a1a2e"/>
    </linearGradient>
    <linearGradient id="nodeAmazon" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%"  stop-color="#ff6b00"/>
      <stop offset="100%" stop-color="#ff9900"/>
    </linearGradient>
    <linearGradient id="nodeFlipkart" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%"  stop-color="#1a5fc8"/>
      <stop offset="100%" stop-color="#2874f0"/>
    </linearGradient>
    <linearGradient id="nodeOrch" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%"  stop-color="#6d28d9"/>
      <stop offset="100%" stop-color="#7c3aed"/>
    </linearGradient>
    <linearGradient id="nodeExcel" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%"  stop-color="#065f46"/>
      <stop offset="100%" stop-color="#10b981"/>
    </linearGradient>
    <marker id="arrowPurple" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
      <path d="M0,0 L0,6 L8,3 z" fill="#a855f7"/>
    </marker>
    <marker id="arrowGreen" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
      <path d="M0,0 L0,6 L8,3 z" fill="#10b981"/>
    </marker>
    <marker id="arrowAmz" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
      <path d="M0,0 L0,6 L8,3 z" fill="#ff9900"/>
    </marker>
    <marker id="arrowFlip" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
      <path d="M0,0 L0,6 L8,3 z" fill="#2874f0"/>
    </marker>
    <filter id="nodeShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#7c3aed" flood-opacity="0.3"/>
    </filter>
    <filter id="glowGreen">
      <feGaussianBlur stdDeviation="4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <rect width="860" height="520" rx="16" fill="url(#flowBg)"/>

  <!-- Title -->
  <text x="430" y="38" font-family="Segoe UI,Arial" font-size="16" font-weight="700"
        text-anchor="middle" fill="#e2e8f0" letter-spacing="2">END-TO-END FLOW</text>

  <!-- ── Step 1: Excel In ── -->
  <g transform="translate(30,70)">
    <rect width="130" height="70" rx="12" fill="url(#nodeExcel)" filter="url(#nodeShadow)"/>
    <text x="65" y="28" font-family="Segoe UI,Arial" font-size="22" text-anchor="middle">📊</text>
    <text x="65" y="48" font-family="Segoe UI,Arial" font-size="12" font-weight="700"
          text-anchor="middle" fill="white">Excel</text>
    <text x="65" y="62" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#d1fae5">returns.xlsx</text>
  </g>

  <!-- Arrow Excel → Orchestrator -->
  <line x1="162" y1="105" x2="238" y2="105" stroke="#10b981" stroke-width="2"
        marker-end="url(#arrowGreen)" stroke-dasharray="5,3">
    <animate attributeName="stroke-dashoffset" values="0;-16" dur="1s" repeatCount="indefinite"/>
  </line>
  <text x="200" y="98" font-family="Arial" font-size="9" fill="#10b981" text-anchor="middle">read</text>

  <!-- ── Step 2: Orchestrator ── -->
  <g transform="translate(240,55)">
    <rect width="150" height="100" rx="12" fill="url(#nodeOrch)" filter="url(#nodeShadow)"/>
    <text x="75" y="30" font-family="Segoe UI,Arial" font-size="20" text-anchor="middle">🧠</text>
    <text x="75" y="52" font-family="Segoe UI,Arial" font-size="13" font-weight="700"
          text-anchor="middle" fill="white">Orchestrator</text>
    <text x="75" y="68" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#ddd6fe">Routes · Manages</text>
    <text x="75" y="82" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#ddd6fe">Partial Success</text>
    <animate attributeName="opacity" values="1;0.85;1" dur="2s" repeatCount="indefinite"/>
  </g>

  <!-- Arrow Orch → Amazon -->
  <path d="M390,80 C440,80 460,130 500,155" stroke="#ff9900" stroke-width="2" fill="none"
        marker-end="url(#arrowAmz)" stroke-dasharray="5,3">
    <animate attributeName="stroke-dashoffset" values="0;-16" dur="0.8s" repeatCount="indefinite"/>
  </path>
  <text x="452" y="105" font-family="Arial" font-size="9" fill="#ff9900">Amazon tasks</text>

  <!-- Arrow Orch → Flipkart -->
  <path d="M390,115 C440,115 460,230 500,260" stroke="#2874f0" stroke-width="2" fill="none"
        marker-end="url(#arrowFlip)" stroke-dasharray="5,3">
    <animate attributeName="stroke-dashoffset" values="0;-16" dur="1.1s" repeatCount="indefinite"/>
  </path>
  <text x="452" y="215" font-family="Arial" font-size="9" fill="#2874f0">Flipkart tasks</text>

  <!-- ── Amazon Agent ── -->
  <g transform="translate(502,130)">
    <rect width="150" height="90" rx="12" fill="url(#nodeAmazon)" filter="url(#nodeShadow)"/>
    <text x="75" y="28" font-family="Segoe UI,Arial" font-size="18" text-anchor="middle">🛒</text>
    <text x="75" y="48" font-family="Segoe UI,Arial" font-size="13" font-weight="700"
          text-anchor="middle" fill="white">Amazon Agent</text>
    <text x="75" y="63" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#fff3e0">Login → Orders</text>
    <text x="75" y="76" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#fff3e0">Select → Confirm</text>
  </g>

  <!-- ── Flipkart Agent ── -->
  <g transform="translate(502,240)">
    <rect width="150" height="90" rx="12" fill="url(#nodeFlipkart)" filter="url(#nodeShadow)"/>
    <text x="75" y="28" font-family="Segoe UI,Arial" font-size="18" text-anchor="middle">🏪</text>
    <text x="75" y="48" font-family="Segoe UI,Arial" font-size="13" font-weight="700"
          text-anchor="middle" fill="white">Flipkart Agent</text>
    <text x="75" y="63" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#e8f0fe">OTP Login</text>
    <text x="75" y="76" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#e8f0fe">Per-item Return</text>
  </g>

  <!-- Arrow Amazon → Browser -->
  <line x1="654" y1="175" x2="706" y2="175" stroke="#ff9900" stroke-width="2"
        marker-end="url(#arrowAmz)" stroke-dasharray="4,3">
    <animate attributeName="stroke-dashoffset" values="0;-14" dur="0.6s" repeatCount="indefinite"/>
  </line>

  <!-- Arrow Flipkart → Browser -->
  <line x1="654" y1="285" x2="706" y2="230" stroke="#2874f0" stroke-width="2"
        marker-end="url(#arrowFlip)" stroke-dasharray="4,3">
    <animate attributeName="stroke-dashoffset" values="0;-14" dur="0.7s" repeatCount="indefinite"/>
  </line>

  <!-- ── Browser Engine ── -->
  <g transform="translate(708,140)">
    <rect width="130" height="140" rx="12" fill="#1e293b" stroke="#7c3aed" stroke-width="1.5"
          filter="url(#nodeShadow)"/>
    <text x="65" y="28" font-family="Segoe UI,Arial" font-size="18" text-anchor="middle">🌐</text>
    <text x="65" y="48" font-family="Segoe UI,Arial" font-size="12" font-weight="700"
          text-anchor="middle" fill="#e2e8f0">Browser</text>
    <text x="65" y="62" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#94a3b8">Playwright</text>
    <!-- Mini browser window -->
    <rect x="15" y="72" width="100" height="55" rx="4" fill="#0f172a"/>
    <rect x="15" y="72" width="100" height="12" rx="4" fill="#1e3a5f"/>
    <circle cx="24" cy="78" r="3" fill="#ef4444"/>
    <circle cx="33" cy="78" r="3" fill="#f59e0b"/>
    <circle cx="42" cy="78" r="3" fill="#10b981"/>
    <!-- Animated cursor -->
    <rect x="25" y="92" width="60" height="4" rx="2" fill="#334155"/>
    <rect x="25" y="100" width="40" height="4" rx="2" fill="#334155"/>
    <rect x="25" y="108" width="50" height="4" rx="2" fill="#334155"/>
    <line x1="87" y1="90" x2="90" y2="115" stroke="#a855f7" stroke-width="1.5">
      <animateTransform attributeName="transform" type="translate"
        values="0,0;-30,5;10,10;-20,-5;0,0" dur="3s" repeatCount="indefinite"/>
    </line>
  </g>

  <!-- ── Return back to Excel ── -->
  <path d="M240,155 C200,155 180,350 95,350" stroke="#10b981" stroke-width="2.5" fill="none"
        marker-end="url(#arrowGreen)" stroke-dasharray="6,3">
    <animate attributeName="stroke-dashoffset" values="0;-18" dur="1.2s" repeatCount="indefinite"/>
  </path>

  <!-- ── Excel Out ── -->
  <g transform="translate(30,315)">
    <rect width="130" height="70" rx="12" fill="url(#nodeExcel)" filter="url(#glowGreen)"/>
    <text x="65" y="26" font-family="Segoe UI,Arial" font-size="20" text-anchor="middle">✅</text>
    <text x="65" y="46" font-family="Segoe UI,Arial" font-size="12" font-weight="700"
          text-anchor="middle" fill="white">Write-Back</text>
    <text x="65" y="60" font-family="Segoe UI,Arial" font-size="9"
          text-anchor="middle" fill="#d1fae5">Per row · Real-time</text>
    <animate attributeName="opacity" values="0.7;1;0.7" dur="1.5s" repeatCount="indefinite"/>
  </g>

  <!-- ── Partial Success callout ── -->
  <g transform="translate(230,280)">
    <rect width="230" height="110" rx="10" fill="#1e1b4b" stroke="#7c3aed" stroke-width="1"/>
    <text x="115" y="22" font-family="Segoe UI,Arial" font-size="12" font-weight="700"
          text-anchor="middle" fill="#a5b4fc">⚡ Partial Success Logic</text>
    <text x="16" y="42" font-family="Arial" font-size="10" fill="#c7d2fe">✓  Item A → Return placed</text>
    <text x="16" y="58" font-family="Arial" font-size="10" fill="#fca5a5">✗  Item B → Out of window</text>
    <text x="16" y="74" font-family="Arial" font-size="10" fill="#c7d2fe">✓  Item C → Return placed</text>
    <rect x="14" y="84" width="202" height="18" rx="4" fill="#312e81"/>
    <text x="115" y="96" font-family="Arial" font-size="9" text-anchor="middle"
          fill="#a5b4fc">B flagged → A &amp; C still complete</text>
  </g>

  <!-- ── Security callout ── -->
  <g transform="translate(480,360)">
    <rect width="200" height="100" rx="10" fill="#1e1b4b" stroke="#7c3aed" stroke-width="1"/>
    <text x="100" y="22" font-family="Segoe UI,Arial" font-size="12" font-weight="700"
          text-anchor="middle" fill="#a5b4fc">🔐 Credential Vault</text>
    <text x="16" y="42" font-family="Arial" font-size="10" fill="#c7d2fe">AES-128 encrypted</text>
    <text x="16" y="58" font-family="Arial" font-size="10" fill="#c7d2fe">Memory-only · Never on disk</text>
    <text x="16" y="74" font-family="Arial" font-size="10" fill="#c7d2fe">Wiped after run</text>
    <text x="16" y="90" font-family="Arial" font-size="10" fill="#86efac">Popup UI → no .env needed</text>
  </g>

  <!-- ── Error taxonomy ── -->
  <g transform="translate(30,420)">
    <rect width="430" height="80" rx="10" fill="#1e293b" stroke="#475569" stroke-width="1"/>
    <text x="215" y="20" font-family="Segoe UI,Arial" font-size="11" font-weight="700"
          text-anchor="middle" fill="#94a3b8">ERROR TAXONOMY</text>
    <!-- error chips -->
    <rect x="10"  y="30" width="90"  height="20" rx="10" fill="#7f1d1d"/>
    <text x="55"  y="44" font-family="Arial" font-size="9" text-anchor="middle" fill="#fca5a5">OUT_OF_WINDOW</text>
    <rect x="110" y="30" width="90"  height="20" rx="10" fill="#78350f"/>
    <text x="155" y="44" font-family="Arial" font-size="9" text-anchor="middle" fill="#fcd34d">CAPTCHA_BLOCKED</text>
    <rect x="210" y="30" width="80"  height="20" rx="10" fill="#1e3a5f"/>
    <text x="250" y="44" font-family="Arial" font-size="9" text-anchor="middle" fill="#93c5fd">ITEM_NOT_FOUND</text>
    <rect x="300" y="30" width="75"  height="20" rx="10" fill="#3b0764"/>
    <text x="337" y="44" font-family="Arial" font-size="9" text-anchor="middle" fill="#d8b4fe">LOGIN_FAILED</text>
    <rect x="10"  y="56" width="85"  height="20" rx="10" fill="#064e3b"/>
    <text x="52"  y="70" font-family="Arial" font-size="9" text-anchor="middle" fill="#6ee7b7">RETURN_EXISTS</text>
    <rect x="105" y="56" width="85"  height="20" rx="10" fill="#1e3a5f"/>
    <text x="147" y="70" font-family="Arial" font-size="9" text-anchor="middle" fill="#93c5fd">NETWORK_ERROR</text>
    <rect x="200" y="56" width="60"  height="20" rx="10" fill="#374151"/>
    <text x="230" y="70" font-family="Arial" font-size="9" text-anchor="middle" fill="#d1d5db">UNKNOWN</text>
  </g>
</svg>

</div>

---

## 🏗️ Architecture

<div align="center">

<svg width="820" height="300" viewBox="0 0 820 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="archBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f0f1a"/>
      <stop offset="100%" stop-color="#1a1a2e"/>
    </linearGradient>
  </defs>
  <rect width="820" height="300" rx="14" fill="url(#archBg)"/>

  <!-- Layer labels -->
  <text x="16" y="55"  font-family="Segoe UI,Arial" font-size="9" fill="#475569" transform="rotate(-90,16,55)">ENTRY</text>
  <text x="16" y="130" font-family="Segoe UI,Arial" font-size="9" fill="#475569" transform="rotate(-90,16,130)">LOGIC</text>
  <text x="16" y="210" font-family="Segoe UI,Arial" font-size="9" fill="#475569" transform="rotate(-90,16,210)">INFRA</text>

  <!-- Layer 1: Entry -->
  <rect x="30" y="20" width="760" height="54" rx="8" fill="#1e293b" stroke="#334155" stroke-width="1"/>
  <rect x="340" y="20" width="140" height="54" rx="8" fill="#312e81" stroke="#6d28d9" stroke-width="1.5"/>
  <text x="410" y="50" font-family="Segoe UI,Arial" font-size="13" font-weight="700" text-anchor="middle" fill="#a5b4fc">main.py  +  Credential Popup</text>
  <text x="200" y="50" font-family="Segoe UI,Arial" font-size="10" text-anchor="middle" fill="#64748b">CLI args · Logging · Vault lifecycle</text>
  <text x="620" y="50" font-family="Segoe UI,Arial" font-size="10" text-anchor="middle" fill="#64748b">AES-128 Vault · Wipe on exit</text>

  <!-- Connector -->
  <line x1="410" y1="74" x2="410" y2="96" stroke="#6d28d9" stroke-width="2" stroke-dasharray="4,2"/>

  <!-- Layer 2: Logic -->
  <rect x="30" y="96" width="760" height="68" rx="8" fill="#1e293b" stroke="#334155" stroke-width="1"/>
  <!-- Orchestrator -->
  <rect x="300" y="106" width="220" height="48" rx="8" fill="#4c1d95" stroke="#7c3aed" stroke-width="1.5"/>
  <text x="410" y="126" font-family="Segoe UI,Arial" font-size="12" font-weight="700" text-anchor="middle" fill="white">Orchestrator</text>
  <text x="410" y="142" font-family="Segoe UI,Arial" font-size="9" text-anchor="middle" fill="#ddd6fe">Route · Retry · Partial-success · Summary</text>
  <!-- Amazon sub -->
  <rect x="60" y="110" width="110" height="40" rx="6" fill="#92400e" stroke="#f59e0b" stroke-width="1"/>
  <text x="115" y="128" font-family="Segoe UI,Arial" font-size="10" font-weight="700" text-anchor="middle" fill="white">Amazon Agent</text>
  <text x="115" y="142" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#fde68a">Login · Return flow</text>
  <line x1="300" y1="130" x2="170" y2="130" stroke="#f59e0b" stroke-width="1.5" stroke-dasharray="4,2"/>
  <!-- Flipkart sub -->
  <rect x="650" y="110" width="120" height="40" rx="6" fill="#1e3a8a" stroke="#3b82f6" stroke-width="1"/>
  <text x="710" y="128" font-family="Segoe UI,Arial" font-size="10" font-weight="700" text-anchor="middle" fill="white">Flipkart Agent</text>
  <text x="710" y="142" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#bfdbfe">OTP · Per-item</text>
  <line x1="520" y1="130" x2="650" y2="130" stroke="#3b82f6" stroke-width="1.5" stroke-dasharray="4,2"/>

  <!-- Connector -->
  <line x1="200" y1="164" x2="200" y2="186" stroke="#334155" stroke-width="1.5" stroke-dasharray="3,2"/>
  <line x1="410" y1="164" x2="410" y2="186" stroke="#334155" stroke-width="1.5" stroke-dasharray="3,2"/>
  <line x1="620" y1="164" x2="620" y2="186" stroke="#334155" stroke-width="1.5" stroke-dasharray="3,2"/>

  <!-- Layer 3: Infrastructure -->
  <rect x="30" y="186" width="760" height="80" rx="8" fill="#1e293b" stroke="#334155" stroke-width="1"/>
  <!-- Excel Reader -->
  <rect x="46" y="200" width="140" height="52" rx="6" fill="#065f46" stroke="#10b981" stroke-width="1"/>
  <text x="116" y="222" font-family="Segoe UI,Arial" font-size="10" font-weight="700" text-anchor="middle" fill="white">📊 Excel I/O</text>
  <text x="116" y="236" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#a7f3d0">reader · writer</text>
  <text x="116" y="247" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#a7f3d0">Thread-safe lock</text>
  <!-- Browser Engine -->
  <rect x="200" y="200" width="140" height="52" rx="6" fill="#1e3a5f" stroke="#3b82f6" stroke-width="1"/>
  <text x="270" y="222" font-family="Segoe UI,Arial" font-size="10" font-weight="700" text-anchor="middle" fill="white">🌐 Browser Engine</text>
  <text x="270" y="236" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#bfdbfe">Playwright · Sessions</text>
  <text x="270" y="247" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#bfdbfe">Stealth layer</text>
  <!-- Error Classifier -->
  <rect x="354" y="200" width="140" height="52" rx="6" fill="#3b0764" stroke="#a855f7" stroke-width="1"/>
  <text x="424" y="222" font-family="Segoe UI,Arial" font-size="10" font-weight="700" text-anchor="middle" fill="white">⚡ Error Classifier</text>
  <text x="424" y="236" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#e9d5ff">7 error codes</text>
  <text x="424" y="247" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#e9d5ff">Page-text signals</text>
  <!-- Security Vault -->
  <rect x="508" y="200" width="140" height="52" rx="6" fill="#1c1917" stroke="#78716c" stroke-width="1"/>
  <text x="578" y="222" font-family="Segoe UI,Arial" font-size="10" font-weight="700" text-anchor="middle" fill="white">🔐 Security Vault</text>
  <text x="578" y="236" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#d6d3d1">AES-128 Fernet</text>
  <text x="578" y="247" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#d6d3d1">Memory-only</text>
  <!-- Data Models -->
  <rect x="662" y="200" width="114" height="52" rx="6" fill="#172554" stroke="#60a5fa" stroke-width="1"/>
  <text x="719" y="222" font-family="Segoe UI,Arial" font-size="10" font-weight="700" text-anchor="middle" fill="white">📦 Models</text>
  <text x="719" y="236" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#bfdbfe">ReturnTask</text>
  <text x="719" y="247" font-family="Segoe UI,Arial" font-size="8" text-anchor="middle" fill="#bfdbfe">Enums · Contracts</text>
</svg>

</div>

---

## 🚀 Quick Start

<div align="center">

<svg width="820" height="380" viewBox="0 0 820 380" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="qsBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0a0a14"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
  </defs>
  <rect width="820" height="380" rx="14" fill="url(#qsBg)"/>

  <!-- Step circles with animated appearance -->
  <!-- Step 1 -->
  <circle cx="60" cy="68" r="26" fill="#312e81" stroke="#6d28d9" stroke-width="2">
    <animate attributeName="stroke-opacity" values="1;0.4;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="60" y="74" font-family="Segoe UI,Arial" font-size="18" font-weight="900"
        text-anchor="middle" fill="#a5b4fc">1</text>
  <rect x="102" y="44" width="690" height="48" rx="8" fill="#1e293b"/>
  <text x="122" y="64" font-family="Consolas,monospace" font-size="12" fill="#a855f7">$</text>
  <text x="138" y="64" font-family="Consolas,monospace" font-size="12" fill="#e2e8f0">pip install -r requirements.txt</text>
  <text x="122" y="82" font-family="Consolas,monospace" font-size="12" fill="#a855f7">$</text>
  <text x="138" y="82" font-family="Consolas,monospace" font-size="12" fill="#e2e8f0">playwright install chromium</text>
  <text x="680" y="64" font-family="Arial" font-size="10" fill="#64748b">Install deps</text>

  <!-- Step 2 -->
  <circle cx="60" cy="162" r="26" fill="#064e3b" stroke="#10b981" stroke-width="2">
    <animate attributeName="stroke-opacity" values="1;0.4;1" dur="2.5s" repeatCount="indefinite"/>
  </circle>
  <text x="60" y="168" font-family="Segoe UI,Arial" font-size="18" font-weight="900"
        text-anchor="middle" fill="#6ee7b7">2</text>
  <rect x="102" y="138" width="690" height="48" rx="8" fill="#1e293b"/>
  <text x="122" y="158" font-family="Consolas,monospace" font-size="12" fill="#a855f7">$</text>
  <text x="138" y="158" font-family="Consolas,monospace" font-size="12" fill="#e2e8f0">python main.py --template --excel data/returns.xlsx</text>
  <text x="122" y="176" font-family="Consolas,monospace" font-size="12" fill="#64748b"># Fill in: Platform · Order ID · SKU · Return Reason · Window End</text>
  <text x="680" y="158" font-family="Arial" font-size="10" fill="#10b981">Create Excel</text>

  <!-- Step 3 -->
  <circle cx="60" cy="256" r="26" fill="#92400e" stroke="#f59e0b" stroke-width="2">
    <animate attributeName="stroke-opacity" values="1;0.4;1" dur="3s" repeatCount="indefinite"/>
  </circle>
  <text x="60" y="262" font-family="Segoe UI,Arial" font-size="18" font-weight="900"
        text-anchor="middle" fill="#fcd34d">3</text>
  <rect x="102" y="232" width="690" height="48" rx="8" fill="#1e293b"/>
  <text x="122" y="252" font-family="Consolas,monospace" font-size="12" fill="#a855f7">$</text>
  <text x="138" y="252" font-family="Consolas,monospace" font-size="12" fill="#e2e8f0">python main.py --excel data/returns.xlsx</text>
  <text x="122" y="270" font-family="Consolas,monospace" font-size="12" fill="#64748b"># Popup appears → enter credentials → browser opens → done</text>
  <text x="680" y="252" font-family="Arial" font-size="10" fill="#f59e0b">Run agent</text>

  <!-- Step connectors -->
  <line x1="60" y1="94" x2="60" y2="136" stroke="#334155" stroke-width="2" stroke-dasharray="3,2"/>
  <line x1="60" y1="188" x2="60" y2="232" stroke="#334155" stroke-width="2" stroke-dasharray="3,2"/>

  <!-- Result box -->
  <rect x="102" y="310" width="690" height="54" rx="8" fill="#0f2918" stroke="#10b981" stroke-width="1.5"/>
  <text x="122" y="330" font-family="Consolas,monospace" font-size="11" fill="#10b981">✓  Return placed · Return ID: RMA-9834721 · Refund: ₹1,299  → Excel row 2: Done</text>
  <text x="122" y="350" font-family="Consolas,monospace" font-size="11" fill="#fca5a5">✗  Out of window · SKU: NK-DFIT-M                          → Excel row 3: Needs human review</text>
  <circle cx="790" cy="337" r="18" fill="#10b981" opacity="0.15">
    <animate attributeName="r" values="14;22;14" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="790" y="342" font-family="Arial" font-size="14" text-anchor="middle" fill="#10b981">✓</text>
</svg>

</div>

---

## 🛡️ Bot-Avoidance — Stealth Layer

<div align="center">

<svg width="820" height="220" viewBox="0 0 820 220" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="stealthBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%"  stop-color="#0f0f1a"/>
      <stop offset="100%" stop-color="#1a1a2e"/>
    </linearGradient>
  </defs>
  <rect width="820" height="220" rx="14" fill="url(#stealthBg)"/>
  <text x="410" y="32" font-family="Segoe UI,Arial" font-size="14" font-weight="700"
        text-anchor="middle" fill="#94a3b8" letter-spacing="3">HOW THE AGENT LOOKS HUMAN TO PLATFORMS</text>

  <!-- Technique cards -->
  <!-- Card 1 -->
  <g transform="translate(20,50)">
    <rect width="115" height="130" rx="10" fill="#1e293b" stroke="#334155" stroke-width="1"/>
    <text x="57" y="30" font-family="Arial" font-size="24" text-anchor="middle">🖱️</text>
    <text x="57" y="55" font-family="Segoe UI,Arial" font-size="10" font-weight="700"
          text-anchor="middle" fill="#e2e8f0">Bezier Mouse</text>
    <text x="57" y="70" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">60-step cubic</text>
    <text x="57" y="83" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">bezier curves</text>
    <text x="57" y="96" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">Accel/decel</text>
    <!-- Bezier preview -->
    <path d="M15,120 Q40,100 57,115 Q74,130 100,110" stroke="#a855f7" stroke-width="1.5" fill="none"/>
    <circle cx="57" cy="115" r="3" fill="#a855f7">
      <animateMotion path="M15,120 Q40,100 57,115 Q74,130 100,110" dur="2s" repeatCount="indefinite"/>
    </circle>
  </g>
  <!-- Card 2 -->
  <g transform="translate(145,50)">
    <rect width="115" height="130" rx="10" fill="#1e293b" stroke="#334155" stroke-width="1"/>
    <text x="57" y="30" font-family="Arial" font-size="24" text-anchor="middle">⌨️</text>
    <text x="57" y="55" font-family="Segoe UI,Arial" font-size="10" font-weight="700"
          text-anchor="middle" fill="#e2e8f0">Human Typing</text>
    <text x="57" y="70" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">70–160ms/char</text>
    <text x="57" y="83" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">~50–85 WPM</text>
    <text x="57" y="96" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">Varied rhythm</text>
    <!-- Typing animation -->
    <rect x="10" y="108" width="0" height="12" rx="2" fill="#06b6d4">
      <animate attributeName="width" values="0;90;90;0" dur="2.5s" repeatCount="indefinite"/>
    </rect>
    <rect x="10" y="108" width="2" height="12" rx="1" fill="#e2e8f0">
      <animateTransform attributeName="transform" type="translate"
        values="0,0;90,0;90,0;0,0" dur="2.5s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="1;0;1;1" dur="2.5s" repeatCount="indefinite"/>
    </rect>
  </g>
  <!-- Card 3 -->
  <g transform="translate(270,50)">
    <rect width="115" height="130" rx="10" fill="#1e293b" stroke="#334155" stroke-width="1"/>
    <text x="57" y="30" font-family="Arial" font-size="24" text-anchor="middle">📜</text>
    <text x="57" y="55" font-family="Segoe UI,Arial" font-size="10" font-weight="700"
          text-anchor="middle" fill="#e2e8f0">Smooth Scroll</text>
    <text x="57" y="70" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">JS scrollBy</text>
    <text x="57" y="83" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">behavior:smooth</text>
    <text x="57" y="96" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">No wheel events</text>
    <!-- Scroll arrow -->
    <line x1="57" y1="108" x2="57" y2="130" stroke="#10b981" stroke-width="2">
      <animate attributeName="y1" values="108;100;108" dur="1.5s" repeatCount="indefinite"/>
    </line>
    <polygon points="50,125 64,125 57,135" fill="#10b981">
      <animate attributeName="opacity" values="1;0.3;1" dur="1.5s" repeatCount="indefinite"/>
    </polygon>
  </g>
  <!-- Card 4 -->
  <g transform="translate(395,50)">
    <rect width="115" height="130" rx="10" fill="#1e293b" stroke="#334155" stroke-width="1"/>
    <text x="57" y="30" font-family="Arial" font-size="24" text-anchor="middle">🕵️</text>
    <text x="57" y="55" font-family="Segoe UI,Arial" font-size="10" font-weight="700"
          text-anchor="middle" fill="#e2e8f0">No Webdriver</text>
    <text x="57" y="70" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">navigator.</text>
    <text x="57" y="83" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">webdriver=undef</text>
    <text x="57" y="96" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">Chrome plugins ✓</text>
    <text x="57" y="115" font-family="Consolas,monospace" font-size="7" text-anchor="middle" fill="#86efac">fingerprint: clean</text>
    <circle cx="57" cy="128" r="6" fill="#10b981" opacity="0.3">
      <animate attributeName="opacity" values="0.3;0.8;0.3" dur="1.5s" repeatCount="indefinite"/>
    </circle>
    <text x="57" y="131" font-family="Arial" font-size="8" text-anchor="middle" fill="#10b981">✓</text>
  </g>
  <!-- Card 5 -->
  <g transform="translate(520,50)">
    <rect width="115" height="130" rx="10" fill="#1e293b" stroke="#334155" stroke-width="1"/>
    <text x="57" y="30" font-family="Arial" font-size="24" text-anchor="middle">🍪</text>
    <text x="57" y="55" font-family="Segoe UI,Arial" font-size="10" font-weight="700"
          text-anchor="middle" fill="#e2e8f0">Session Reuse</text>
    <text x="57" y="70" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">Cookies saved</text>
    <text x="57" y="83" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">Login once only</text>
    <text x="57" y="96" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">Per-platform</text>
    <rect x="15" y="108" width="85" height="16" rx="4" fill="#065f46"/>
    <text x="57" y="120" font-family="Arial" font-size="8" text-anchor="middle" fill="#6ee7b7">session active ✓</text>
  </g>
  <!-- Card 6 -->
  <g transform="translate(645,50)">
    <rect width="115" height="130" rx="10" fill="#1e293b" stroke="#334155" stroke-width="1"/>
    <text x="57" y="30" font-family="Arial" font-size="24" text-anchor="middle">🌍</text>
    <text x="57" y="55" font-family="Segoe UI,Arial" font-size="10" font-weight="700"
          text-anchor="middle" fill="#e2e8f0">Real Locale</text>
    <text x="57" y="70" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">en-IN locale</text>
    <text x="57" y="83" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">Asia/Kolkata TZ</text>
    <text x="57" y="96" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">Delhi geoloc</text>
    <text x="57" y="115" font-family="Consolas,monospace" font-size="7" text-anchor="middle" fill="#fcd34d">28.6°N 77.2°E</text>
  </g>
</svg>

</div>

---

## 📊 Excel Contract

<div align="center">

<svg width="820" height="160" viewBox="0 0 820 160" xmlns="http://www.w3.org/2000/svg">
  <rect width="820" height="160" rx="12" fill="#0a0a14"/>
  <!-- Header row -->
  <rect x="10" y="10" width="800" height="34" rx="6" fill="#065f46"/>
  <text x="20" y="32" font-family="Segoe UI,Arial" font-size="10" font-weight="700" fill="#6ee7b7">Platform</text>
  <text x="100" y="32" font-family="Segoe UI,Arial" font-size="10" font-weight="700" fill="#6ee7b7">Order ID</text>
  <text x="230" y="32" font-family="Segoe UI,Arial" font-size="10" font-weight="700" fill="#6ee7b7">SKU</text>
  <text x="310" y="32" font-family="Segoe UI,Arial" font-size="10" font-weight="700" fill="#6ee7b7">Return Reason</text>
  <text x="450" y="32" font-family="Segoe UI,Arial" font-size="10" font-weight="700" fill="#6ee7b7">Window End</text>
  <text x="540" y="32" font-family="Segoe UI,Arial" font-size="10" font-weight="700" fill="#fcd34d">↓ Return ID</text>
  <text x="630" y="32" font-family="Segoe UI,Arial" font-size="10" font-weight="700" fill="#fcd34d">↓ Refund</text>
  <text x="700" y="32" font-family="Segoe UI,Arial" font-size="10" font-weight="700" fill="#fcd34d">↓ Status</text>
  <!-- Row 1 success -->
  <rect x="10" y="52" width="800" height="28" rx="4" fill="#052e16"/>
  <text x="20" y="70" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">Amazon</text>
  <text x="100" y="70" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">408-3946750-4712</text>
  <text x="230" y="70" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">BOAT-255PRO</text>
  <text x="310" y="70" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">Defective item</text>
  <text x="450" y="70" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">2026-08-15</text>
  <text x="540" y="70" font-family="Consolas,monospace" font-size="10" fill="#86efac">RMA-98347</text>
  <text x="630" y="70" font-family="Consolas,monospace" font-size="10" fill="#86efac">₹1,299</text>
  <rect x="698" y="57" width="50" height="16" rx="8" fill="#10b981"/>
  <text x="723" y="69" font-family="Arial" font-size="8" text-anchor="middle" fill="white" font-weight="700">Done</text>
  <!-- Row 2 partial fail -->
  <rect x="10" y="88" width="800" height="28" rx="4" fill="#1c0a09"/>
  <text x="20" y="106" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">Flipkart</text>
  <text x="100" y="106" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">OD112345678901</text>
  <text x="230" y="106" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">NK-AM270-10UK</text>
  <text x="310" y="106" font-family="Consolas,monospace" font-size="10" fill="#e2e8f0">Wrong size</text>
  <text x="450" y="106" font-family="Consolas,monospace" font-size="10" fill="#fca5a5">2026-07-20 ⚠</text>
  <text x="540" y="106" font-family="Consolas,monospace" font-size="10" fill="#94a3b8">—</text>
  <text x="630" y="106" font-family="Consolas,monospace" font-size="10" fill="#94a3b8">—</text>
  <rect x="698" y="93" width="104" height="16" rx="8" fill="#7f1d1d"/>
  <text x="750" y="105" font-family="Arial" font-size="7" text-anchor="middle" fill="#fca5a5" font-weight="700">Needs Review</text>
  <!-- Legend -->
  <rect x="10" y="124" width="12" height="12" rx="2" fill="#065f46"/>
  <text x="28" y="134" font-family="Arial" font-size="9" fill="#6ee7b7">Pre-filled by you</text>
  <rect x="180" y="124" width="12" height="12" rx="2" fill="#4c1d95"/>
  <text x="198" y="134" font-family="Arial" font-size="9" fill="#fcd34d">Written by agent</text>
  <rect x="360" y="124" width="12" height="12" rx="2" fill="#7f1d1d"/>
  <text x="378" y="134" font-family="Arial" font-size="9" fill="#fca5a5">Flagged for human review</text>
</svg>

</div>

---

## 🔐 Security Model

<div align="center">

<svg width="820" height="200" viewBox="0 0 820 200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="secBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0a0014"/>
      <stop offset="100%" stop-color="#1a0a2e"/>
    </linearGradient>
  </defs>
  <rect width="820" height="200" rx="14" fill="url(#secBg)"/>

  <!-- Flow: user → popup → vault → agent → wipe -->
  <!-- User -->
  <g transform="translate(30,70)">
    <circle cx="40" cy="30" r="28" fill="#1e1b4b" stroke="#6d28d9" stroke-width="1.5"/>
    <text x="40" y="20" font-family="Arial" font-size="20" text-anchor="middle">👤</text>
    <text x="40" y="38" font-family="Arial" font-size="9" text-anchor="middle" fill="#a5b4fc">User</text>
    <text x="40" y="72" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">types password</text>
  </g>

  <!-- Arrow 1 -->
  <line x1="100" y1="100" x2="150" y2="100" stroke="#6d28d9" stroke-width="2"
        marker-end="url(#arrowPurple)" stroke-dasharray="4,2">
    <animate attributeName="stroke-dashoffset" values="0;-12" dur="1s" repeatCount="indefinite"/>
  </line>
  <text x="125" y="94" font-family="Arial" font-size="8" text-anchor="middle" fill="#64748b">plaintext</text>

  <!-- Popup -->
  <g transform="translate(152,60)">
    <rect width="110" height="80" rx="8" fill="#1e1b4b" stroke="#7c3aed" stroke-width="1.5"/>
    <text x="55" y="22" font-family="Arial" font-size="16" text-anchor="middle">🖥️</text>
    <text x="55" y="40" font-family="Arial" font-size="10" font-weight="700" text-anchor="middle" fill="#e2e8f0">Popup UI</text>
    <text x="55" y="54" font-family="Arial" font-size="8" text-anchor="middle" fill="#a5b4fc">Tk StringVar</text>
    <text x="55" y="67" font-family="Arial" font-size="8" text-anchor="middle" fill="#a5b4fc">zeroed on Submit</text>
  </g>

  <!-- Arrow 2 -->
  <line x1="264" y1="100" x2="314" y2="100" stroke="#7c3aed" stroke-width="2"
        marker-end="url(#arrowPurple)" stroke-dasharray="4,2">
    <animate attributeName="stroke-dashoffset" values="0;-12" dur="1s" repeatCount="indefinite"/>
  </line>
  <text x="289" y="93" font-family="Arial" font-size="8" text-anchor="middle" fill="#7c3aed">encrypt</text>

  <!-- Vault -->
  <g transform="translate(316,55)">
    <rect width="120" height="90" rx="8" fill="#1c0a3e" stroke="#a855f7" stroke-width="2"/>
    <text x="60" y="26" font-family="Arial" font-size="18" text-anchor="middle">🔐</text>
    <text x="60" y="46" font-family="Arial" font-size="11" font-weight="700" text-anchor="middle" fill="#e9d5ff">AES Vault</text>
    <text x="60" y="60" font-family="Arial" font-size="8" text-anchor="middle" fill="#c4b5fd">Fernet AES-128</text>
    <text x="60" y="73" font-family="Arial" font-size="8" text-anchor="middle" fill="#c4b5fd">RAM only</text>
    <text x="60" y="86" font-family="Arial" font-size="8" text-anchor="middle" fill="#86efac">never on disk</text>
    <animate attributeName="opacity" values="1;0.85;1" dur="2s" repeatCount="indefinite"/>
  </g>

  <!-- Arrow 3 -->
  <line x1="438" y1="100" x2="488" y2="100" stroke="#a855f7" stroke-width="2"
        marker-end="url(#arrowPurple)" stroke-dasharray="4,2">
    <animate attributeName="stroke-dashoffset" values="0;-12" dur="1s" repeatCount="indefinite"/>
  </line>
  <text x="463" y="93" font-family="Arial" font-size="8" text-anchor="middle" fill="#a855f7">decrypt</text>
  <text x="463" y="108" font-family="Arial" font-size="7" text-anchor="middle" fill="#64748b">(use &amp; discard)</text>

  <!-- Agent -->
  <g transform="translate(490,60)">
    <rect width="110" height="80" rx="8" fill="#1e293b" stroke="#6d28d9" stroke-width="1.5"/>
    <text x="55" y="22" font-family="Arial" font-size="18" text-anchor="middle">🤖</text>
    <text x="55" y="40" font-family="Arial" font-size="11" font-weight="700" text-anchor="middle" fill="#e2e8f0">Agent</text>
    <text x="55" y="54" font-family="Arial" font-size="8" text-anchor="middle" fill="#94a3b8">uses cred once</text>
    <text x="55" y="67" font-family="Arial" font-size="8" text-anchor="middle" fill="#94a3b8">types into browser</text>
  </g>

  <!-- Arrow 4 -->
  <line x1="602" y1="100" x2="652" y2="100" stroke="#ef4444" stroke-width="2"
        marker-end="url(#arrowFlip)" stroke-dasharray="4,2">
    <animate attributeName="stroke-dashoffset" values="0;-12" dur="1s" repeatCount="indefinite"/>
  </line>
  <text x="627" y="93" font-family="Arial" font-size="8" text-anchor="middle" fill="#ef4444">wipe</text>

  <!-- Wipe -->
  <g transform="translate(654,65)">
    <circle cx="50" cy="35" r="35" fill="#1c0606" stroke="#ef4444" stroke-width="1.5"/>
    <text x="50" y="28" font-family="Arial" font-size="20" text-anchor="middle">🔥</text>
    <text x="50" y="46" font-family="Arial" font-size="9" font-weight="700" text-anchor="middle" fill="#fca5a5">Vault Wiped</text>
    <animate attributeName="opacity" values="0.7;1;0.7" dur="1.5s" repeatCount="indefinite"/>
  </g>

  <!-- What never happens -->
  <rect x="30" y="170" width="760" height="22" rx="6" fill="#1c0a09"/>
  <text x="410" y="184" font-family="Arial" font-size="9" text-anchor="middle" fill="#fca5a5">
    🚫 Never written to .env  ·  Never in os.environ  ·  Never in logs  ·  Never on disk  ·  Wiped after every run
  </text>
</svg>

</div>

---

## 📈 Project Stats

<div align="center">

<svg width="820" height="120" viewBox="0 0 820 120" xmlns="http://www.w3.org/2000/svg">
  <rect width="820" height="120" rx="12" fill="#0f0f1a"/>

  <!-- Stat 1 -->
  <g transform="translate(40,20)">
    <text x="60" y="32" font-family="Segoe UI,Arial" font-size="32" font-weight="900" text-anchor="middle" fill="#a855f7">2,570</text>
    <text x="60" y="50" font-family="Arial" font-size="11" text-anchor="middle" fill="#64748b">lines of code</text>
    <text x="60" y="65" font-family="Arial" font-size="9" text-anchor="middle" fill="#475569">21 source files</text>
    <line x1="10" y1="80" x2="110" y2="80" stroke="#7c3aed" stroke-width="1.5" stroke-dasharray="3,2"/>
  </g>

  <!-- Stat 2 -->
  <g transform="translate(190,20)">
    <text x="60" y="32" font-family="Segoe UI,Arial" font-size="32" font-weight="900" text-anchor="middle" fill="#10b981">36</text>
    <text x="60" y="50" font-family="Arial" font-size="11" text-anchor="middle" fill="#64748b">passing tests</text>
    <text x="60" y="65" font-family="Arial" font-size="9" text-anchor="middle" fill="#475569">666 test lines</text>
    <line x1="10" y1="80" x2="110" y2="80" stroke="#10b981" stroke-width="1.5" stroke-dasharray="3,2"/>
  </g>

  <!-- Stat 3 -->
  <g transform="translate(340,20)">
    <text x="60" y="32" font-family="Segoe UI,Arial" font-size="32" font-weight="900" text-anchor="middle" fill="#f59e0b">7</text>
    <text x="60" y="50" font-family="Arial" font-size="11" text-anchor="middle" fill="#64748b">error codes</text>
    <text x="60" y="65" font-family="Arial" font-size="9" text-anchor="middle" fill="#475569">all classified</text>
    <line x1="10" y1="80" x2="110" y2="80" stroke="#f59e0b" stroke-width="1.5" stroke-dasharray="3,2"/>
  </g>

  <!-- Stat 4 -->
  <g transform="translate(490,20)">
    <text x="60" y="32" font-family="Segoe UI,Arial" font-size="32" font-weight="900" text-anchor="middle" fill="#06b6d4">2</text>
    <text x="60" y="50" font-family="Arial" font-size="11" text-anchor="middle" fill="#64748b">platforms</text>
    <text x="60" y="65" font-family="Arial" font-size="9" text-anchor="middle" fill="#475569">Amazon + Flipkart</text>
    <line x1="10" y1="80" x2="110" y2="80" stroke="#06b6d4" stroke-width="1.5" stroke-dasharray="3,2"/>
  </g>

  <!-- Stat 5 -->
  <g transform="translate(640,20)">
    <text x="60" y="32" font-family="Segoe UI,Arial" font-size="32" font-weight="900" text-anchor="middle" fill="#ec4899">60</text>
    <text x="60" y="50" font-family="Arial" font-size="11" text-anchor="middle" fill="#64748b">mouse steps</text>
    <text x="60" y="65" font-family="Arial" font-size="9" text-anchor="middle" fill="#475569">bezier per move</text>
    <line x1="10" y1="80" x2="110" y2="80" stroke="#ec4899" stroke-width="1.5" stroke-dasharray="3,2"/>
  </g>
</svg>

</div>

---

## ⚙️ CLI Reference

```bash
python main.py --excel data/returns.xlsx          # normal run
python main.py --excel data/returns.xlsx --dry-run    # safe test, no submits
python main.py --excel data/returns.xlsx --headless   # invisible browser
python main.py --excel data/returns.xlsx --concurrency 2  # Amazon + Flipkart parallel
python main.py --platform amazon                  # only Amazon rows
python main.py --platform flipkart                # only Flipkart rows
python main.py --template --excel data/returns.xlsx  # create blank template
python main.py --no-popup                         # skip UI, use .env instead
```

---

## 📁 Project Structure

```
return-agent/
├── main.py                    Entry point · CLI · credential lifecycle
├── src/
│   ├── orchestrator.py        Brain: reads Excel → routes → writes back
│   ├── models/return_task.py  Data contract: ReturnTask + all enums
│   ├── agents/
│   │   ├── base_agent.py      Abstract base: retry loop, CAPTCHA detection
│   │   ├── amazon_agent.py    Amazon India: login → orders → return flow
│   │   └── flipkart_agent.py  Flipkart: OTP login → per-item return flow
│   ├── browser/
│   │   ├── engine.py          Playwright lifecycle + session persistence
│   │   └── stealth.py         Bot-avoidance + smooth human interactions
│   ├── excel/
│   │   ├── reader.py          Load pending rows from .xlsx
│   │   └── writer.py          Thread-safe per-row write-back
│   ├── errors/
│   │   ├── exceptions.py      Typed exception hierarchy
│   │   └── classifier.py      Maps any error → ErrorCode → task state
│   ├── security/vault.py      AES-128 encrypted credential store
│   └── ui/credential_popup.py Dark-theme Tkinter credential intake UI
├── tests/                     36 passing unit + scenario tests
├── data/returns.xlsx          Your input/output file
├── screenshots/               Error screenshots auto-saved here
├── browser_data/              Saved login sessions (one per platform)
└── logs/agent_run.log         Full run log with timestamps
```

---

<div align="center">

<svg width="600" height="50" viewBox="0 0 600 50" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="footGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%"   stop-color="#7c3aed" stop-opacity="0"/>
      <stop offset="50%"  stop-color="#7c3aed"/>
      <stop offset="100%" stop-color="#7c3aed" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="0" y1="1" x2="600" y2="1" stroke="url(#footGrad)" stroke-width="1"/>
  <text x="300" y="30" font-family="Segoe UI,Arial" font-size="13" text-anchor="middle" fill="#475569">
    Built with Playwright · Python 3.11 · openpyxl · cryptography · Tkinter
  </text>
  <line x1="0" y1="49" x2="600" y2="49" stroke="url(#footGrad)" stroke-width="1"/>
</svg>

</div>
