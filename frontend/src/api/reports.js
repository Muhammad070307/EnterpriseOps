
import api from "./axios";

/**
 * Safely extract data from an Axios response.
 *
 * Some Django REST Framework endpoints return:
 * - an array directly
 * - a paginated object: { results: [...] }
 *
 * This helper supports both formats.
 */
function extractList(response) {
  const data = response?.data;

  if (Array.isArray(data)) {
    return data;
  }

  if (Array.isArray(data?.results)) {
    return data.results;
  }

  return [];
}

/**
 * Extract useful information from an Axios error.
 */
function getApiError(error) {
  return {
    status: error?.response?.status || null,

    message:
      error?.response?.data?.detail ||
      error?.response?.data?.message ||
      error?.message ||
      "Unknown API error.",
  };
}


/**
 * Load all data required by the Reports page.
 *
 * Promise.allSettled() is intentionally used so that
 * one failed endpoint does not prevent the other reports
 * from loading.
 */
export async function getReportData() {
  const results = await Promise.allSettled([
    api.get("/employees/"),
    api.get("/inventory/"),
    api.get("/equipment/"),
    api.get("/work-orders/"),
    api.get("/incidents/"),
  ]);

  const [
    employees,
    inventory,
    equipment,
    workOrders,
    incidents,
  ] = results;


  /*
   * ------------------------------------------------------
   * EMPLOYEES
   * ------------------------------------------------------
   */

  let employeeError = null;

  if (employees.status === "rejected") {
    employeeError = getApiError(employees.reason);

    console.error(
      "Reports API - Employees failed:",
      employees.reason
    );
  }


  /*
   * ------------------------------------------------------
   * INVENTORY
   * ------------------------------------------------------
   */

  let inventoryError = null;

  if (inventory.status === "rejected") {
    inventoryError = getApiError(inventory.reason);

    console.error(
      "Reports API - Inventory failed:",
      inventory.reason
    );
  }


  /*
   * ------------------------------------------------------
   * EQUIPMENT
   * ------------------------------------------------------
   */

  let equipmentError = null;

  if (equipment.status === "rejected") {
    equipmentError = getApiError(equipment.reason);

    console.error(
      "Reports API - Equipment failed:",
      equipment.reason
    );
  }


  /*
   * ------------------------------------------------------
   * WORK ORDERS
   * ------------------------------------------------------
   */

  let workOrderError = null;

  if (workOrders.status === "rejected") {
    workOrderError = getApiError(workOrders.reason);

    console.error(
      "Reports API - Work Orders failed:",
      workOrders.reason
    );
  }


  /*
   * ------------------------------------------------------
   * INCIDENTS
   * ------------------------------------------------------
   */

  let incidentError = null;

  if (incidents.status === "rejected") {
    incidentError = getApiError(incidents.reason);

    console.error(
      "Reports API - Incidents failed:",
      incidents.reason
    );
  }


  /*
   * ------------------------------------------------------
   * RETURN REPORT DATA
   * ------------------------------------------------------
   */

  return {
    employees:
      employees.status === "fulfilled"
        ? extractList(employees.value)
        : [],

    inventory:
      inventory.status === "fulfilled"
        ? extractList(inventory.value)
        : [],

    equipment:
      equipment.status === "fulfilled"
        ? extractList(equipment.value)
        : [],

    workOrders:
      workOrders.status === "fulfilled"
        ? extractList(workOrders.value)
        : [],

    incidents:
      incidents.status === "fulfilled"
        ? extractList(incidents.value)
        : [],


    /*
     * ----------------------------------------------------
     * ERROR FLAGS
     * ----------------------------------------------------
     */

    errors: {
      employees: employees.status === "rejected",
      inventory: inventory.status === "rejected",
      equipment: equipment.status === "rejected",
      workOrders: workOrders.status === "rejected",
      incidents: incidents.status === "rejected",
    },


    /*
     * ----------------------------------------------------
     * ERROR DETAILS
     *
     * These are useful for debugging without exposing
     * them directly to the user interface.
     * ----------------------------------------------------
     */

    errorDetails: {
      employees: employeeError,
      inventory: inventoryError,
      equipment: equipmentError,
      workOrders: workOrderError,
      incidents: incidentError,
    },
  };
}
