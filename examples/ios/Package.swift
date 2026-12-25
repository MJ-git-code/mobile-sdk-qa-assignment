// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "HarborSDKSessionRefresh",
    platforms: [.macOS(.v13)],
    products: [
        .library(name: "HarborSDK", targets: ["HarborSDK"])
    ],
    targets: [
        .target(name: "HarborSDK"),
        .testTarget(name: "HarborSDKTests", dependencies: ["HarborSDK"])
    ]
)
