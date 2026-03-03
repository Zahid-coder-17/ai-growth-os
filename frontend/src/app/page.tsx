import { redirect } from "next/navigation";

// Root page redirects to workspaces
export default function RootPage() {
    redirect("/workspaces");
}
