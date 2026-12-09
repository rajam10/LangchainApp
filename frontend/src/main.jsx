
import React from "react";
import ReactDOM from "react-dom/client";

import {
  BrowserRouter
} from "react-router";

import {
  CssBaseline,
  ThemeProvider,
  createTheme
} from "@mui/material";

import App from "./App";

import "./index.css";


const theme = createTheme({

  palette: {

    mode: "light",

    primary: {
      main: "#4F46E5",
    },

    secondary: {
      main: "#64748B",
    },

    background: {
      default: "#F8FAFC",
      paper: "#FFFFFF",
    },

    success: {
      main: "#16A34A",
    },
  },

  shape: {
    borderRadius: 12,
  },

  typography: {
    fontFamily: [
      "Inter",
      "Roboto",
      "Arial",
      "sans-serif",
    ].join(","),
  },

  components: {

    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: "none",
          fontWeight: 600,
        },
      },
    },

    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: "none",
        },
      },
    },
  },
});


ReactDOM.createRoot(
  document.getElementById("root")
).render(

  <React.StrictMode>

    <ThemeProvider theme={theme}>

      <CssBaseline />

      <BrowserRouter>

        <App />

      </BrowserRouter>

    </ThemeProvider>

  </React.StrictMode>

);
