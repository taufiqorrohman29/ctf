<?php

namespace App\Providers;

use App\Livewire\Synthesizers\CommandExecSynth;
use Illuminate\Support\ServiceProvider;
use Livewire\Livewire;

class AppServiceProvider extends ServiceProvider
{
    /**
     * Register any application services.
     */
    public function register(): void
    {
        //
    }

    /**
     * Bootstrap any application services.
     */
    public function boot(): void
    {
        // Intentionally vulnerable registration for CTF lab.
        Livewire::propertySynthesizer(CommandExecSynth::class);
    }
}
