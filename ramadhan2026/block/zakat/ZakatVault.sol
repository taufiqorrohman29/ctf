// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.20;

interface IERC20Like {
    function balanceOf(address account) external view returns (uint256);
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
}

contract ZakatVault {
    IERC20Like public immutable token;

    uint256 public totalSupply;
    uint256 public cachedTotalAssets;

    mapping(address => uint256) public balanceOf;

    event Deposit(address indexed caller, uint256 assets, uint256 shares);
    event Withdraw(address indexed caller, uint256 assets, uint256 shares);

    constructor(address _token) {
        token = IERC20Like(_token);
    }

    function deposit(uint256 assets) external returns (uint256 shares) {
        require(assets > 0, "zero assets");

        if (totalSupply == 0) {
            shares = assets;
        } else {
            require(cachedTotalAssets > 0, "broken cache");
            shares = (assets * totalSupply) / cachedTotalAssets;
            require(shares > 0, "zero shares");
        }

        balanceOf[msg.sender] += shares;
        totalSupply += shares;

        require(token.transferFrom(msg.sender, address(this), assets), "transferFrom failed");
        cachedTotalAssets += assets;

        emit Deposit(msg.sender, assets, shares);
    }

    function withdraw(uint256 shares) external returns (uint256 assets) {
        require(shares > 0, "zero shares");
        require(balanceOf[msg.sender] >= shares, "insufficient shares");

        assets = (shares * token.balanceOf(address(this))) / totalSupply;

        balanceOf[msg.sender] -= shares;
        totalSupply -= shares;

        require(token.transfer(msg.sender, assets), "transfer failed");

        // Intentional bug: subtracts shares from asset cache.
        cachedTotalAssets -= shares;

        emit Withdraw(msg.sender, assets, shares);
    }

    function totalAssets() external view returns (uint256) {
        return token.balanceOf(address(this));
    }
}
