import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  transpilePackages: ["@x402/core", "@x402/evm", "@x402/extensions", "@x402/next"],
};

export default nextConfig;
