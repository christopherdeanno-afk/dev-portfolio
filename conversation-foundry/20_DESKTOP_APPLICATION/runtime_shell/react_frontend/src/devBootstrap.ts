import { DevelopmentDesktopAPI } from "./developmentDesktopApi.js";
import { createFoundryApp } from "./foundryApp.js";
declare global { interface Window { React: any; ReactDOM: any; } }
const React = window.React; const ReactDOM = window.ReactDOM;
if (!React || !ReactDOM) throw new Error("Development React runtime is unavailable");
const api = new DevelopmentDesktopAPI(); const App = createFoundryApp(React, api); const root = document.getElementById("root");
if (!root) throw new Error("#root is missing");
ReactDOM.render(React.createElement(App), root);
