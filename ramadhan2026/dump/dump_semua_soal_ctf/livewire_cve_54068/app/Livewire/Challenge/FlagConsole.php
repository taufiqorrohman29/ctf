<?php

namespace App\Livewire\Challenge;

use Livewire\Component;

class FlagConsole extends Component
{
    public array $profile = ['tema' => 'muhasabah'];
    public string $status = 'Perbaiki niat sebelum memperbaiki langkah.';
    public array $nasehat = [
        'Mulailah hari dengan shalat tepat waktu, karena disiplin ibadah melatih disiplin hidup.',
        'Jaga lisan dari menyakiti, sebab kalimat yang lembut bisa menyembuhkan hati.',
        'Ketika rezeki terasa sempit, perbanyak syukur agar hati tidak ikut sempit.',
        'Jika marah datang, tahan sejenak dan ingat bahwa menang bukan selalu membalas.',
        'Sisihkan waktu untuk orang tua dan keluarga, karena berbakti adalah pintu keberkahan.',
        'Belajar tidak harus menunggu mood, keistiqamahan kecil lebih kuat dari semangat sesaat.',
    ];

    public function render()
    {
        return view('livewire.challenge.flag-console');
    }
}
