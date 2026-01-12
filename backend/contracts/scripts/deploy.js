const hre = require("hardhat");

async function main() {
  console.log("Deploying contracts...");

  // Deploy DealContract
  const DealContract = await hre.ethers.getContractFactory("DealContract");
  const dealContract = await DealContract.deploy();
  await dealContract.waitForDeployment();
  console.log("DealContract deployed to:", await dealContract.getAddress());

  // Deploy EvidenceContract
  const EvidenceContract = await hre.ethers.getContractFactory("EvidenceContract");
  const evidenceContract = await EvidenceContract.deploy();
  await evidenceContract.waitForDeployment();
  console.log("EvidenceContract deployed to:", await evidenceContract.getAddress());

  // Deploy ArbitrationContract
  const ArbitrationContract = await hre.ethers.getContractFactory("ArbitrationContract");
  const arbitrationContract = await ArbitrationContract.deploy();
  await arbitrationContract.waitForDeployment();
  console.log("ArbitrationContract deployed to:", await arbitrationContract.getAddress());

  console.log("\nDeployment addresses:");
  console.log("DEAL_CONTRACT_ADDRESS=", await dealContract.getAddress());
  console.log("EVIDENCE_CONTRACT_ADDRESS=", await evidenceContract.getAddress());
  console.log("ARBITRATION_CONTRACT_ADDRESS=", await arbitrationContract.getAddress());
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
