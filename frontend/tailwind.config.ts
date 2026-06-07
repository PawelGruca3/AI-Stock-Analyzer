import type { Config } from "tailwindcss";

export default {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        base: {
          950: "#070A12",
          900: "#0B1220",
          800: "#111B2E"
        }
      }
    }
  },
  plugins: []
} satisfies Config;

