<section class="majelis-panel">
    <h2>Majelis Nasehat Harian</h2>
    <p class="lead">Isi hati dengan dzikir, isi pikiran dengan ilmu, isi langkah dengan amal.</p>

    <ul class="nasehat-list">
        @foreach ($nasehat as $item)
            <li>{{ $item }}</li>
        @endforeach
    </ul>

    <blockquote>{{ $status }}</blockquote>
</section>
