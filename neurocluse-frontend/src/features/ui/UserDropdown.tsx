import { Avatar, AvatarFallback, AvatarImage } from "@shared/ui/avatar";
import { Button } from "@shared/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@shared/ui/dropdown-menu";
import { ChevronDown } from "lucide-react";
import { Link } from "react-router-dom";
import { observer } from "mobx-react-lite";
import { authStore } from "@features/auth/store/authStore";

export const UserDropdown = observer(() => {
  if (!authStore.user) {
    return null;
  }

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" className="flex h-9 items-center gap-3">
          <div className="flex items-center gap-1">
            <ChevronDown className="w-4 h-4" />
            <span className="font-bold">{authStore.userDisplayName}</span>
          </div>
          <Avatar>
            <AvatarImage 
              src={authStore.user.avatar || undefined} 
              alt={authStore.userDisplayName}
            />
            <AvatarFallback>{authStore.userInitials}</AvatarFallback>
          </Avatar>
        </Button>
      </DropdownMenuTrigger>

      <DropdownMenuContent align="end">
        <DropdownMenuItem asChild>
          <Link to="/profile">Профиль</Link>
        </DropdownMenuItem>
        <DropdownMenuItem onClick={() => authStore.logout()}>
          Выйти
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
});
