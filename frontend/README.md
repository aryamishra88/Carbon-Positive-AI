# CarbonPositive AI — Frontend Application

Modern React 18 single-page dashboard built with **Vite**, configured for rapid spatial visualization, interactive vector maps, and seamless integration with the FastAPI backend.

---

## Getting Started

### 1. Install Dependencies
```bash
npm install
```

### 2. Run Local Development Server
```bash
npm run dev
```

The application will start on [http://localhost:5173](http://localhost:5173).

---

## Backend Proxy Integration

Vite is configured in `vite.config.js` to automatically proxy all requests starting with `/api` to the local FastAPI backend running at `http://127.0.0.1:8000`.
