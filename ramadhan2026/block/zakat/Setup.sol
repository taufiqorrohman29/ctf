// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.20;

import "./MockUSDC.sol";
import "./ZakatVault.sol";

contract Setup {
    MockUSDC public immutable token;
    ZakatVault public immutable vault;
    address public immutable player;

    uint256 public constant PLAYER_START = 100 * 1e6;
    uint256 public constant INITIAL_VAULT_DEPOSIT = 1_000 * 1e6;
    uint256 public constant DIRECT_DONATION = 9_000 * 1e6;
    uint256 public constant SOLVE_TARGET = 8_000 * 1e6;

    constructor(address _player) payable {
        player = _player;

        token = new MockUSDC();
        vault = new ZakatVault(address(token));

        token.mint(address(this), 20_000 * 1e6);

        token.approve(address(vault), type(uint256).max);
        vault.deposit(INITIAL_VAULT_DEPOSIT);

        // Intentional accounting desync: vault receives assets without syncing cache.
        token.transfer(address(vault), DIRECT_DONATION);

        token.transfer(player, PLAYER_START);
    }

    function isSolved() external view returns (bool) {
        return token.balanceOf(player) >= SOLVE_TARGET;
    }
}
