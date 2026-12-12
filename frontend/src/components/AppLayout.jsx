
import { useState } from "react";

import {
  AppBar,
  Box,
  Drawer,
  Toolbar,
  Typography,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  IconButton,
  useMediaQuery,
  useTheme,
  Divider,
} from "@mui/material";

import {
  Dashboard as DashboardIcon,
  Chat as ChatIcon,
  LibraryBooks as LibraryIcon,
  Settings as SettingsIcon,
  Menu as MenuIcon,
  Psychology as LogoIcon,
  SmartToy as SmartToyIcon,
  Approval as ApprovalIcon
} from "@mui/icons-material";

import {
  NavLink,
  Outlet,
  useLocation,
} from "react-router";

const drawerWidth = 250;

const navigationItems = [
  {
    label: "Dashboard",
    path: "/",
    icon: <DashboardIcon />,
  },
  {
    label: "AI Chat",
    path: "/chat",
    icon: <ChatIcon />,
  },
  {
    label: "Knowledge Base",
    path: "/knowledge",
    icon: <LibraryIcon />,
  },
  {
    label: "Settings",
    path: "/settings",
    icon: <SettingsIcon />,
  },
  {
    label: "AI Agent",
    path: "/agent",
    icon: <SmartToyIcon />,
  },
  {
    label: "Approvals",
    path: "/approvals",
    icon: <ApprovalIcon />,
  }
];


export default function AppLayout() {

  const theme = useTheme();

  const isMobile = useMediaQuery(
    theme.breakpoints.down("md")
  );

  const [mobileOpen, setMobileOpen] = useState(false);

  const location = useLocation();

  const currentPage =
    navigationItems.find(
      (item) => item.path === location.pathname
    )?.label || "Dashboard";


  const drawerContent = (

    <Box>

      <Toolbar sx={{ gap: 1.5 }}>

        <LogoIcon
          color="primary"
          fontSize="large"
        />

        <Box>

          <Typography
            variant="h6"
            fontWeight={800}
            color="primary"
          >
            Knowly AI
          </Typography>

          <Typography
            variant="caption"
            color="text.secondary"
          >
            Knowledge Assistant
          </Typography>

        </Box>

      </Toolbar>

      <Divider />

      <Box sx={{ p: 2 }}>

        <Typography
          variant="overline"
          color="text.secondary"
        >
          Workspace
        </Typography>

        <List sx={{ mt: 1 }}>

          {navigationItems.map((item) => (

            <ListItemButton

              key={item.path}

              component={NavLink}

              to={item.path}

              selected={
                location.pathname === item.path
              }

              onClick={() => setMobileOpen(false)}

              sx={{
                borderRadius: 2,
                mb: 0.5,
                "&.Mui-selected": {
                  backgroundColor: "primary.light",
                  color: "primary.main",
                  "& .MuiListItemIcon-root": {
                    color: "primary.main",
                  },
                },
              }}

            >

              <ListItemIcon>
                {item.icon}
              </ListItemIcon>

              <ListItemText
                primary={item.label}
              />

            </ListItemButton>

          ))}

        </List>

      </Box>

      <Box
        sx={{
          p: 2,
          mt: 2,
        }}
      >

        <Divider sx={{ mb: 2 }} />

        <Typography
          variant="caption"
          color="text.secondary"
        >
          Knowly AI
        </Typography>

        <Typography
          variant="body2"
          color="text.secondary"
        >
          Personal AI Knowledge Assistant
        </Typography>

      </Box>

    </Box>

  );


  return (

    <Box sx={{ display: "flex", minHeight: "100vh" }}>

      <AppBar
        position="fixed"
        elevation={0}
        color="inherit"
        sx={{
          width: {
            md: `calc(100% - ${drawerWidth}px)`,
          },
          ml: {
            md: `${drawerWidth}px`,
          },
          borderBottom: "1px solid",
          borderColor: "divider",
        }}
      >

        <Toolbar>

          {isMobile && (

            <IconButton
              onClick={() => setMobileOpen(true)}
              edge="start"
              sx={{ mr: 2 }}
            >
              <MenuIcon />
            </IconButton>

          )}

          <Typography
            variant="h6"
            fontWeight={700}
            sx={{ flexGrow: 1 }}
          >
            {currentPage}
          </Typography>

          <Typography
            variant="caption"
            color="text.secondary"
          >
            AI Knowledge Workspace
          </Typography>

        </Toolbar>

      </AppBar>


      <Box
        component="nav"
        sx={{
          width: {
            md: drawerWidth,
          },
          flexShrink: {
            md: 0,
          },
        }}
      >

        <Drawer

          variant="temporary"

          open={mobileOpen}

          onClose={() => setMobileOpen(false)}

          ModalProps={{
            keepMounted: true,
          }}

          sx={{
            display: {
              xs: "block",
              md: "none",
            },
            "& .MuiDrawer-paper": {
              width: drawerWidth,
            },
          }}

        >

          {drawerContent}

        </Drawer>


        <Drawer

          variant="permanent"

          open

          sx={{
            display: {
              xs: "none",
              md: "block",
            },
            "& .MuiDrawer-paper": {
              width: drawerWidth,
              boxSizing: "border-box",
              borderRight: "1px solid",
              borderColor: "divider",
            },
          }}

        >

          {drawerContent}

        </Drawer>

      </Box>


      <Box
        component="main"
        sx={{
          flexGrow: 1,
          minWidth: 0,
          p: {
            xs: 2,
            md: 3,
          },
          mt: "64px",
        }}
      >

        <Outlet />

      </Box>

    </Box>

  );

}
