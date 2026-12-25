import React from "react";
import { createFoundryApp } from "../../react_frontend/src/foundryApp";
import { TauriDesktopAPI } from "./desktopBridge";
const App = createFoundryApp(React as any, new TauriDesktopAPI());
export default App;
