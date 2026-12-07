import react from "@vitejs/plugin-react"
import { fileURLToPath, URL } from "node:url"
import { defineConfig } from "vite"

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
  server: {
    port: 5177,
    strictPort: true,
    proxy: {
      "/api": {
        target: "http://localhost:8004",
        changeOrigin: true,
      },
      "/docs": {
        target: "http://localhost:8004",
        changeOrigin: true,
      },
      "/redoc": {
        target: "http://localhost:8004",
        changeOrigin: true,
      },
      "/openapi.json": {
        target: "http://localhost:8004",
        changeOrigin: true,
      },
    },
  },
})
