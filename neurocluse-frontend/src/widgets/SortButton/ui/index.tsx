import { Button } from "@shared/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@shared/ui/dropdown-menu";
import { ListFilter } from "lucide-react";

export const SortButton = ({
  onSortChange,
}: {
  onSortChange: (sortKey: string) => void;
}) => {
  const sortOptions = [
    { label: "По названию (А-Я)", value: "name-asc" },
    { label: "По названию (Я-А)", value: "name-desc" },
    { label: "По дате добавления (новые)", value: "date-desc" },
    { label: "По дате добавления (старые)", value: "date-asc" },
    { label: "По популярности", value: "popularity" },
  ];

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="outline">
          <ListFilter className="mr-2 w-4 h-4" />
          Сортировка
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-56">
        {sortOptions.map((option) => (
          <DropdownMenuItem
            key={option.value}
            onClick={() => onSortChange(option.value)}
          >
            {option.label}
          </DropdownMenuItem>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  );
};
