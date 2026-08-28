import api from "./axios";

export async function getReportData() {
  const results = await Promise.allSettled([
    api.get("/employees/"),
    api.get("/inventory/"),
    api.get("/equipment/"),
    api.get("/work-orders/"),
    api.get("/incidents/"),
  ]);

  const [employees, inventory, equipment, workOrders, incidents] = results;

  return {
    employees:
      employees.status === "fulfilled"
        ? employees.value.data
        : [],

    inventory:
      inventory.status === "fulfilled"
        ? inventory.value.data
        : [],

    equipment:
      equipment.status === "fulfilled"
        ? equipment.value.data
        : [],

    workOrders:
      workOrders.status === "fulfilled"
        ? workOrders.value.data
        : [],

    incidents:
      incidents.status === "fulfilled"
        ? incidents.value.data
        : [],

    errors: {
      employees: employees.status === "rejected",
      inventory: inventory.status === "rejected",
      equipment: equipment.status === "rejected",
      workOrders: workOrders.status === "rejected",
      incidents: incidents.status === "rejected",
    },
  };
}