<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <meta name="csrf-token" content="{{ csrf_token() }}">
    <title>Majelis Hati</title>
    <style>
        :root {
            --bg-a: #f6efe3;
            --bg-b: #e7dccb;
            --paper: #fff8ee;
            --ink: #2f271f;
            --muted: #6a5a4b;
            --accent: #8c5a2f;
            --accent-soft: #d7b693;
            --line: rgba(76, 52, 33, 0.22);
            --shadow: 0 18px 45px rgba(73, 46, 28, 0.18);
        }

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            min-height: 100vh;
            color: var(--ink);
            font-family: "Palatino Linotype", "Book Antiqua", "URW Palladio L", serif;
            background:
                radial-gradient(circle at 10% 0%, rgba(255, 255, 255, 0.6), transparent 42%),
                radial-gradient(circle at 90% 25%, rgba(188, 142, 95, 0.24), transparent 38%),
                linear-gradient(155deg, var(--bg-a), var(--bg-b));
            padding: 32px 18px 44px;
        }

        .backdrop {
            position: fixed;
            inset: 0;
            pointer-events: none;
            background-image: linear-gradient(to right, rgba(140, 90, 47, 0.04) 1px, transparent 1px),
                linear-gradient(to bottom, rgba(140, 90, 47, 0.04) 1px, transparent 1px);
            background-size: 26px 26px;
            opacity: 0.45;
        }

        .frame {
            width: min(920px, 100%);
            margin: 0 auto;
            border: 1px solid var(--line);
            border-radius: 20px;
            background: linear-gradient(170deg, rgba(255, 250, 242, 0.95), rgba(247, 236, 221, 0.92));
            box-shadow: var(--shadow);
            overflow: hidden;
            animation: rise .75s ease both;
        }

        .head {
            padding: 34px 34px 26px;
            border-bottom: 1px solid var(--line);
            background: linear-gradient(180deg, rgba(255, 255, 255, 0.48), rgba(255, 255, 255, 0));
        }

        h1 {
            margin: 0;
            font-size: clamp(2rem, 4vw, 3.1rem);
            letter-spacing: .03em;
            line-height: 1.12;
            color: #3f2d1f;
        }

        .subtitle {
            margin: 12px 0 0;
            max-width: 62ch;
            color: var(--muted);
            font-size: 1.05rem;
            line-height: 1.7;
        }

        .content {
            padding: 28px 34px 34px;
            display: grid;
            gap: 18px;
        }

        .quote-card {
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 16px 18px;
            background: linear-gradient(180deg, var(--paper), rgba(255, 249, 238, 0.72));
            color: #4e3c2c;
            line-height: 1.75;
            transform: translateY(8px);
            opacity: 0;
            animation: fadeUp .55s ease forwards;
        }

        .quote-card:nth-child(1) {
            animation-delay: .12s;
        }

        .quote-card:nth-child(2) {
            animation-delay: .2s;
        }

        .quote-card:nth-child(3) {
            animation-delay: .28s;
        }

        .quote-card strong {
            color: var(--accent);
        }

        .majelis-panel {
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 18px;
            background: linear-gradient(180deg, rgba(255, 248, 235, 0.86), rgba(255, 242, 224, 0.65));
            animation: fadeUp .55s ease .36s both;
        }

        .majelis-panel h2 {
            margin: 0 0 8px;
            color: #583f2a;
            font-size: clamp(1.25rem, 2.5vw, 1.55rem);
            letter-spacing: .02em;
        }

        .lead {
            margin: 0 0 10px;
            color: #6a5848;
            line-height: 1.7;
        }

        .nasehat-list {
            margin: 0;
            padding-left: 20px;
            line-height: 1.7;
            color: #4e4034;
        }

        .nasehat-list li + li {
            margin-top: 8px;
        }

        blockquote {
            margin: 14px 0 0;
            border-left: 4px solid var(--accent-soft);
            padding: 6px 0 6px 12px;
            color: #5f4d3c;
            font-style: italic;
        }

        @keyframes fadeUp {
            to {
                transform: translateY(0);
                opacity: 1;
            }
        }

        @keyframes rise {
            from {
                transform: translateY(16px);
                opacity: 0;
            }
        }

        @media (max-width: 768px) {
            body {
                padding: 18px 12px 24px;
            }

            .head,
            .content {
                padding: 20px 18px;
            }

            .subtitle {
                font-size: 1rem;
            }
        }
    </style>
</head>
<body>
    <div class="backdrop"></div>
    <main class="frame">
        <header class="head">
            <h1>Catatan Hati dan Ceramah Ringkas</h1>
            <p class="subtitle">
                Jadikan ilmu sebagai penuntun, bukan sekadar hiasan. Ilmu yang baik melahirkan adab, dan adab
                menjaga ilmu tetap berkah.
            </p>
        </header>

        <section class="content">
            <article class="quote-card">
                <strong>Nasehat 1:</strong> Jangan menunda taubat hanya karena merasa masih muda. Umur tidak pernah
                memberi jadwal, tetapi amal selalu menunggu keputusan hari ini.
            </article>
            <article class="quote-card">
                <strong>Nasehat 2:</strong> Saat diberi kelapangan, perbanyak berbagi. Saat diuji kesulitan,
                perbanyak sabar. Dua keadaan itu sama-sama jalan menuju kedewasaan iman.
            </article>
            <article class="quote-card">
                <strong>Nasehat 3:</strong> Jangan ukur kemuliaan dari apa yang dipakai, tapi dari apa yang dijaga:
                shalatnya, lisannya, amanahnya, dan bakti kepada orang tuanya.
            </article>

            <section class="majelis-panel">
                <h2>Majelis Nasehat Harian</h2>
                <p class="lead">Isi hati dengan dzikir, isi pikiran dengan ilmu, isi langkah dengan amal.</p>
                <ul class="nasehat-list">
                    <li>Mulailah hari dengan shalat tepat waktu, karena disiplin ibadah melatih disiplin hidup.</li>
                    <li>Jaga lisan dari menyakiti, sebab kalimat yang lembut bisa menyembuhkan hati.</li>
                    <li>Ketika rezeki terasa sempit, perbanyak syukur agar hati tidak ikut sempit.</li>
                    <li>Jika marah datang, tahan sejenak dan ingat bahwa menang bukan selalu membalas.</li>
                    <li>Sisihkan waktu untuk orang tua dan keluarga, karena berbakti adalah pintu keberkahan.</li>
                    <li>Belajar tidak harus menunggu mood, keistiqamahan kecil lebih kuat dari semangat sesaat.</li>
                </ul>
                <blockquote>Perbaiki niat sebelum memperbaiki langkah.</blockquote>
            </section>
        </section>
    </main>
</body>
</html>
