# Phantom Upgrade - Player Source

## Challenge
Upgradeable proxy vault was upgraded from V1 to V2.
Find a way to take privileged control and drain the vault.

## Provided Source
- `contracts/Setup.sol`

## Remote Instance
Open launcher and spawn instance:
- `http://209.97.162.104:35`

You will receive:
- RPC URL
- Player private key
- Setup contract address

## Objective
- Make `Setup.isSolved()` return `true`
- Then call `Setup.getFlag()` from player account

## Flag Format
`RAMADHANCTF{...}`
