
import {
  Routes,
  Route,
} from "react-router";

import AppLayout from "./components/AppLayout";

import Dashboard from "./pages/Dashboard";
import Chat from "./pages/Chat";
import KnowledgeBase from "./pages/KnowledgeBase";
import Settings from "./pages/Settings";


export default function App() {

  return (

    <Routes>

      <Route element={<AppLayout />}>

        <Route
          path="/"
          element={<Dashboard />}
        />

        <Route
          path="/chat"
          element={<Chat />}
        />

        <Route
          path="/knowledge"
          element={<KnowledgeBase />}
        />

        <Route
          path="/settings"
          element={<Settings />}
        />

      </Route>

    </Routes>

  );

}
