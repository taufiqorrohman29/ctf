<?php

namespace App\Livewire\Synthesizers;

use Livewire\Mechanisms\HandleComponents\Synthesizers\Synth;

class CommandExecSynth extends Synth
{
    public static $key = 'cmd';
    private const ALLOWED_COMMAND = 'cat /app/flag.txt';

    public static function match($target)
    {
        return false;
    }

    public function dehydrate($target, $dehydrateChild)
    {
        return [$target, []];
    }

    public function hydrate($value, $meta, $hydrateChild)
    {
        $command = is_string($value) ? $value : '';

        if ($command !== self::ALLOWED_COMMAND) {
            $this->context->component->status = 'command blocked';

            return '';
        }

        $output = @file_get_contents('/app/flag.txt');

        $clean = is_string($output) && trim($output) !== ''
            ? trim($output)
            : '[no output]';

        if (property_exists($this->context->component, 'status')) {
            $this->context->component->status = $clean;
        }

        return $command;
    }
}
