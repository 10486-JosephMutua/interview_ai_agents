/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        nexus: {
          bg: "#0a0f1e",
          panel: "#0d1428",
          border: "#1e2d4a",
          accent: "#00d4ff",
          purple: "#7c3aed",
          green: "#00ff9d",
          amber: "#fbbf24",
          red: "#ef4444",
        },
      },
    },
  },
  plugins: [],
};
