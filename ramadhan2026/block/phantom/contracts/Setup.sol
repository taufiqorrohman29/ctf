// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.24;

interface IVaultV1 {
    function deposit() external payable;
}

interface IProxyAdmin {
    function upgradeTo(address newImplementation) external;
}

contract RamadhanProxy {
    bytes32 private constant IMPLEMENTATION_SLOT =
        bytes32(uint256(keccak256("eip1967.proxy.implementation")) - 1);

    // Intentionally bad: admin is at slot0 and collides with implementation state.
    address public admin;

    constructor(address implementation_, bytes memory initData) payable {
        admin = msg.sender;
        _setImplementation(implementation_);

        if (initData.length > 0) {
            (bool ok, bytes memory reason) = implementation_.delegatecall(initData);
            require(ok, string(reason));
        }
    }

    function upgradeTo(address newImplementation) external {
        require(msg.sender == admin, "not admin");
        _setImplementation(newImplementation);
    }

    function implementation() external view returns (address impl) {
        bytes32 slot = IMPLEMENTATION_SLOT;
        assembly {
            impl := sload(slot)
        }
    }

    function _setImplementation(address newImplementation) internal {
        bytes32 slot = IMPLEMENTATION_SLOT;
        assembly {
            sstore(slot, newImplementation)
        }
    }

    fallback() external payable {
        bytes32 slot = IMPLEMENTATION_SLOT;
        assembly {
            let impl := sload(slot)
            calldatacopy(0, 0, calldatasize())
            let success := delegatecall(gas(), impl, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            switch success
            case 0 {
                revert(0, returndatasize())
            }
            default {
                return(0, returndatasize())
            }
        }
    }

    receive() external payable {}
}

contract VaultV1 {
    // slot0 (collides with proxy.admin)
    address public owner;
    // slot1
    mapping(address => uint256) public balances;
    // slot2
    bool public paused;

    modifier onlyOwner() {
        require(msg.sender == owner, "not owner");
        _;
    }

    function initialize(address _owner) external {
        require(owner == address(0), "already initialized");
        owner = _owner;
    }

    function setPaused(bool _paused) external onlyOwner {
        paused = _paused;
    }

    function deposit() external payable {
        require(!paused, "paused");
        balances[msg.sender] += msg.value;
    }

    function withdraw(uint256 amount) external {
        require(!paused, "paused");
        require(balances[msg.sender] >= amount, "insufficient");
        balances[msg.sender] -= amount;
        (bool ok, ) = payable(msg.sender).call{value: amount}("");
        require(ok, "transfer failed");
    }

    function vaultBalance() external view returns (uint256) {
        return address(this).balance;
    }
}

contract VaultV2 {
    // Intentionally incompatible layout with V1.
    // slot0 in proxy storage was admin/owner in previous versions.
    uint256 public totalShares;
    // slot1 was mapping seed in V1, now used as privileged role.
    address public guardian;
    // mapping slot moved from slot1 to slot2 (collision risk by design)
    mapping(address => uint256) public balances;
    // new init gate at slot3
    bool public initializedV2;

    modifier onlyGuardian() {
        require(msg.sender == guardian, "not guardian");
        _;
    }

    function initializeV2(address _guardian) external {
        require(!initializedV2, "already initialized v2");
        guardian = _guardian;
        initializedV2 = true;
    }

    function emergencySweep(address payable to) external onlyGuardian {
        (bool ok, ) = to.call{value: address(this).balance}("");
        require(ok, "sweep failed");
    }

    function vaultBalance() external view returns (uint256) {
        return address(this).balance;
    }
}

contract Setup {
    string internal constant FLAG =
        "RAMADHANCTF{y4_4ll4h_b1sm1ll4h_gr33n_c4ndl3_7r3nd_n4ik_s4mpe_l3b4r4n_2026}";

    address public immutable player;
    RamadhanProxy public immutable proxy;
    VaultV1 public immutable v1;
    VaultV2 public immutable v2;

    constructor(address _player) payable {
        require(_player != address(0), "bad player");
        require(msg.value == 10 ether, "need exactly 10 ETH");
        player = _player;

        v1 = new VaultV1();
        v2 = new VaultV2();
        proxy = new RamadhanProxy(address(v1), "");

        // Seed vault funds via V1 logic through proxy.
        IVaultV1(address(proxy)).deposit{value: 10 ether}();

        // Admin performs fast upgrade without storage compatibility checks.
        IProxyAdmin(address(proxy)).upgradeTo(address(v2));
    }

    function isSolved() public view returns (bool) {
        (bool ok1, bytes memory data1) = address(proxy).staticcall(
            abi.encodeWithSignature("guardian()")
        );
        if (!ok1 || data1.length == 0) {
            return false;
        }

        address guardian = abi.decode(data1, (address));
        return guardian == player && address(proxy).balance < 0.01 ether;
    }

    function getFlag() external view returns (string memory) {
        require(msg.sender == player, "not player");
        require(isSolved(), "not solved");
        return FLAG;
    }

    function challengeInfo()
        external
        view
        returns (
            address playerAddress,
            address proxyAddress,
            address v1Address,
            address v2Address,
            uint256 vaultBalanceWei,
            bool solved
        )
    {
        playerAddress = player;
        proxyAddress = address(proxy);
        v1Address = address(v1);
        v2Address = address(v2);
        vaultBalanceWei = address(proxy).balance;
        solved = isSolved();
    }
}
