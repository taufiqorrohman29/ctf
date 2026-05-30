<?php

use Illuminate\Support\Facades\Route;
use Livewire\Livewire;

Route::get('/', function () {
    return view('challenge');
});

Route::get('/catatan-state', function () {
    $html = Livewire::mount('challenge.flag-console');

    if (! preg_match('/wire:snapshot="([^"]+)"/', $html, $match)) {
        abort(500, 'snapshot unavailable');
    }

    return response()->json([
        'snapshot' => html_entity_decode($match[1], ENT_QUOTES | ENT_HTML5, 'UTF-8'),
        'csrf' => csrf_token(),
    ]);
});
