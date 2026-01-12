// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title EvidenceContract
 * @dev Anchors evidence Merkle roots on blockchain for immutability
 */
contract EvidenceContract {
    mapping(uint256 => bytes32) public evidenceRoots;
    mapping(uint256 => uint256) public evidenceTimestamps;

    event EvidenceAnchored(uint256 indexed disputeId, bytes32 merkleRoot, uint256 timestamp);

    /**
     * @dev Anchor evidence Merkle root
     * @param disputeId The dispute ID
     * @param merkleRoot The Merkle root of all evidence
     */
    function anchorEvidence(uint256 disputeId, bytes32 merkleRoot) public {
        evidenceRoots[disputeId] = merkleRoot;
        evidenceTimestamps[disputeId] = block.timestamp;
        
        emit EvidenceAnchored(disputeId, merkleRoot, block.timestamp);
    }

    /**
     * @dev Get evidence Merkle root
     * @param disputeId The dispute ID
     * @return The Merkle root
     */
    function getEvidenceRoot(uint256 disputeId) public view returns (bytes32) {
        return evidenceRoots[disputeId];
    }

    /**
     * @dev Get evidence anchor timestamp
     * @param disputeId The dispute ID
     * @return The timestamp when evidence was anchored
     */
    function getEvidenceTimestamp(uint256 disputeId) public view returns (uint256) {
        return evidenceTimestamps[disputeId];
    }
}
