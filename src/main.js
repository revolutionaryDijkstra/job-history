import { createApp } from "vue";
import {
  BriefcaseBusiness,
  CalendarDays,
  Check,
  Download,
  ExternalLink,
  FilePenLine,
  Filter,
  ListChecks,
  NotebookText,
  Pencil,
  Plus,
  Search,
  Trash2,
  X,
} from "@lucide/vue";
import "./styles.css";
import App from "./App.vue";

const app = createApp(App);

app.component("BriefcaseBusiness", BriefcaseBusiness);
app.component("CalendarDays", CalendarDays);
app.component("Check", Check);
app.component("Download", Download);
app.component("ExternalLink", ExternalLink);
app.component("FilePenLine", FilePenLine);
app.component("Filter", Filter);
app.component("ListChecks", ListChecks);
app.component("NotebookText", NotebookText);
app.component("Pencil", Pencil);
app.component("Plus", Plus);
app.component("Search", Search);
app.component("Trash2", Trash2);
app.component("X", X);

app.mount("#app");
