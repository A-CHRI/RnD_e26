import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarHeader,
  useSidebar
} from "@/components/ui/sidebar"
import { Item, ItemActions, ItemContent, ItemDescription, ItemHeader } from "@/components/ui/item"
import { Button } from "@/components/ui/button"

export function AppSidebar() {
  const { toggleSidebar } = useSidebar()
  return (
      <Sidebar>
        <SidebarHeader>
          <h1 className="scroll-m-20 font-bold tracking-tight text-balance">
            SystemTM Decision Support System
          </h1>
        </SidebarHeader>
        <SidebarContent>
          <SidebarGroup />
            <Item variant="outline">
              <ItemContent>
                <ItemHeader>
                  Compute KPI
                </ItemHeader>
                <ItemDescription>
                  Use integrated computation to determine KPIs of the current system
                </ItemDescription>
              </ItemContent>
              <ItemActions>
                <Button variant="outline" size="sm" onClick={toggleSidebar}>
                  Compute
                </Button>
              </ItemActions>
            </Item>

          <SidebarGroup />
        </SidebarContent>
        <SidebarFooter />
      </Sidebar>
  )
}