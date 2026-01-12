// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title DealContract
 * @dev Manages deal state on blockchain for immutable logging
 */
contract DealContract {
    struct DealState {
        uint256 dealId;
        string stateJson;  // JSON string containing deal state
        uint256 timestamp;
    }

    mapping(uint256 => DealState) public dealStates;
    mapping(uint256 => DealState[]) public dealHistory;

    event DealStateUpdated(uint256 indexed dealId, string stateJson, uint256 timestamp);

    /**
     * @dev Update deal state
     * @param dealId The deal ID
     * @param stateJson JSON string containing deal state (serialized from backend)
     */
    function updateDealState(uint256 dealId, string memory stateJson) public {
        DealState memory newState = DealState({
            dealId: dealId,
            stateJson: stateJson,
            timestamp: block.timestamp
        });
        
        dealStates[dealId] = newState;
        dealHistory[dealId].push(newState);
        
        emit DealStateUpdated(dealId, stateJson, block.timestamp);
    }

    /**
     * @dev Get current deal state
     * @param dealId The deal ID
     * @return JSON string of current deal state
     */
    function getDealState(uint256 dealId) public view returns (string memory) {
        return dealStates[dealId].stateJson;
    }

    /**
     * @dev Get deal state history count
     * @param dealId The deal ID
     * @return Number of state updates
     */
    function getDealHistoryCount(uint256 dealId) public view returns (uint256) {
        return dealHistory[dealId].length;
    }
}
