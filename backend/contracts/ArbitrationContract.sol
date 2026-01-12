// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title ArbitrationContract
 * @dev Logs arbitration decisions on blockchain for finality
 */
contract ArbitrationContract {
    struct Decision {
        uint256 disputeId;
        string decisionJson;  // JSON string containing decision details
        uint256 timestamp;
        address arbitrator;
    }

    mapping(uint256 => Decision) public decisions;
    mapping(uint256 => bool) public hasDecision;

    event DecisionLogged(
        uint256 indexed disputeId,
        string decisionJson,
        address indexed arbitrator,
        uint256 timestamp
    );

    /**
     * @dev Log arbitration decision
     * @param disputeId The dispute ID
     * @param decisionJson JSON string containing decision details (serialized from backend)
     */
    function logDecision(uint256 disputeId, string memory decisionJson) public {
        require(!hasDecision[disputeId], "Decision already logged for this dispute");
        
        Decision memory newDecision = Decision({
            disputeId: disputeId,
            decisionJson: decisionJson,
            timestamp: block.timestamp,
            arbitrator: msg.sender
        });
        
        decisions[disputeId] = newDecision;
        hasDecision[disputeId] = true;
        
        emit DecisionLogged(disputeId, decisionJson, msg.sender, block.timestamp);
    }

    /**
     * @dev Get arbitration decision
     * @param disputeId The dispute ID
     * @return JSON string of decision
     */
    function getDecision(uint256 disputeId) public view returns (string memory) {
        require(hasDecision[disputeId], "No decision logged for this dispute");
        return decisions[disputeId].decisionJson;
    }

    /**
     * @dev Check if decision exists
     * @param disputeId The dispute ID
     * @return True if decision exists
     */
    function decisionExists(uint256 disputeId) public view returns (bool) {
        return hasDecision[disputeId];
    }
}
