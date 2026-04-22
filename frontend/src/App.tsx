import { Button } from "@/components/ui/button"
import {SidebarProvider} from "@/components/ui/sidebar.tsx";
import {AppSidebar} from "@/components/AppSidebar.tsx";
import {AppNavigation} from "@/components/AppNavigation.tsx";

function App() {
  return (
      <SidebarProvider>
        <AppSidebar/>
        <AppNavigation/>

        <div className="flex min-h-svh flex-col items-center justify-center">
          <Button>Click me</Button>
        </div>
      </SidebarProvider>
  )
}

export default App