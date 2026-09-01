from datetime import date, timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from employees.models import Employee
from equipment.models import Equipment
from users.models import User

from .models import WorkOrder


class WorkOrderAPITests(APITestCase):
    def setUp(self):
        self.admin = self.create_user(
            username="admin_test",
            email="admin@test.com",
            role=User.Role.ADMIN,
        )

        self.manager = self.create_user(
            username="manager_test",
            email="manager@test.com",
            role=User.Role.MANAGER,
        )

        self.supervisor = self.create_user(
            username="supervisor_test",
            email="supervisor@test.com",
            role=User.Role.SUPERVISOR,
        )

        self.technician_1 = self.create_user(
            username="tech1_test",
            email="tech1@test.com",
            role=User.Role.TECHNICIAN,
        )

        self.technician_2 = self.create_user(
            username="tech2_test",
            email="tech2@test.com",
            role=User.Role.TECHNICIAN,
        )

        self.employee_1 = self.create_employee(
            employee_id="EMP001",
            user=self.technician_1,
        )

        self.employee_2 = self.create_employee(
            employee_id="EMP002",
            user=self.technician_2,
        )

        self.equipment = Equipment.objects.create(
            equipment_id="EQ001",
            name="Hydraulic Pump",
            category="Mechanical",
            description="Main hydraulic pump",
            serial_number="SN001",
            manufacturer="Enterprise Motors",
            model_number="HP-100",
            location="Plant A",
            status=Equipment.EquipmentStatus.OPERATIONAL,
            assigned_employee=self.employee_1,
        )

        self.work_order = WorkOrder.objects.create(
            work_order_number="WO-0001",
            title="Pump Inspection",
            description="Inspect hydraulic pump",
            equipment=self.equipment,
            assigned_to=self.employee_1,
            priority=WorkOrder.Priority.MEDIUM,
            status=WorkOrder.Status.ASSIGNED,
            scheduled_date=timezone.now(),
            notes="Initial inspection",
        )

        self.other_work_order = WorkOrder.objects.create(
            work_order_number="WO-0002",
            title="Second Pump Inspection",
            description="Inspect another pump",
            equipment=self.equipment,
            assigned_to=self.employee_2,
            priority=WorkOrder.Priority.HIGH,
            status=WorkOrder.Status.ASSIGNED,
        )

    def create_user(self, username, email, role):
        return User.objects.create_user(
            username=username,
            email=email,
            password="TestPassword123!",
            role=role,
        )

    def create_employee(self, employee_id, user):
        return Employee.objects.create(
            employee_id=employee_id,
            user=user,
            department="Maintenance",
            job_title="Technician",
            phone="08000000000",
            date_joined=date.today(),
            employment_status=Employee.EmploymentStatus.ACTIVE,
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    # ============================================================
    # ADMIN
    # ============================================================

    def test_admin_can_view_all_work_orders(self):
        self.authenticate(self.admin)

        response = self.client.get(reverse("work-order-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_admin_can_delete_work_order(self):
        self.authenticate(self.admin)

        response = self.client.delete(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            WorkOrder.objects.filter(
                pk=self.work_order.pk
            ).exists()
        )

    # ============================================================
    # MANAGER
    # ============================================================

    def test_manager_can_view_all_work_orders(self):
        self.authenticate(self.manager)

        response = self.client.get(reverse("work-order-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_manager_cannot_modify_work_order_number(self):
        self.authenticate(self.manager)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "work_order_number": "WO-9999",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.work_order.refresh_from_db()

        self.assertEqual(
            self.work_order.work_order_number,
            "WO-0001",
        )

    def test_manager_cannot_delete_work_order(self):
        self.authenticate(self.manager)

        response = self.client.delete(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.assertTrue(
            WorkOrder.objects.filter(
                pk=self.work_order.pk
            ).exists()
        )

    # ============================================================
    # SUPERVISOR
    # ============================================================

    def test_supervisor_can_view_all_work_orders(self):
        self.authenticate(self.supervisor)

        response = self.client.get(reverse("work-order-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_supervisor_cannot_modify_work_order_number(self):
        self.authenticate(self.supervisor)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "work_order_number": "WO-8888",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_supervisor_cannot_modify_equipment(self):
        self.authenticate(self.supervisor)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "equipment": self.equipment.pk + 1,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_supervisor_cannot_delete_work_order(self):
        self.authenticate(self.supervisor)

        response = self.client.delete(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # ============================================================
    # TECHNICIAN - OBJECT LEVEL ACCESS
    # ============================================================

    def test_technician_only_sees_assigned_work_orders(self):
        self.authenticate(self.technician_1)

        response = self.client.get(reverse("work-order-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["work_order_number"],
            "WO-0001",
        )

    def test_technician_cannot_view_another_technicians_work_order(self):
        self.authenticate(self.technician_1)

        response = self.client.get(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.other_work_order.pk},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    # ============================================================
    # TECHNICIAN - CREATE / DELETE
    # ============================================================

    def test_technician_cannot_create_work_order(self):
        self.authenticate(self.technician_1)

        response = self.client.post(
            reverse("work-order-list"),
            {
                "work_order_number": "WO-0003",
                "title": "Unauthorized Work Order",
                "description": "Should not be created",
                "equipment": self.equipment.pk,
                "assigned_to": self.employee_1.pk,
                "priority": WorkOrder.Priority.MEDIUM,
                "status": WorkOrder.Status.OPEN,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_technician_cannot_delete_work_order(self):
        self.authenticate(self.technician_1)

        response = self.client.delete(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # ============================================================
    # TECHNICIAN - FIELD LEVEL ACCESS
    # ============================================================

    def test_technician_can_update_allowed_fields(self):
        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "status": WorkOrder.Status.IN_PROGRESS,
                "started_at": timezone.now().isoformat(),
                "notes": "Maintenance started.",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.work_order.refresh_from_db()

        self.assertEqual(
            self.work_order.status,
            WorkOrder.Status.IN_PROGRESS,
        )

        self.assertEqual(
            self.work_order.notes,
            "Maintenance started.",
        )

    def test_technician_cannot_change_priority(self):
        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "priority": WorkOrder.Priority.CRITICAL,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_technician_cannot_change_assignment(self):
        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "assigned_to": self.employee_2.pk,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_technician_cannot_change_equipment(self):
        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "equipment": self.equipment.pk,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_technician_cannot_change_title(self):
        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "title": "Unauthorized Title Change",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    # ============================================================
    # BUSINESS VALIDATION
    # ============================================================

    def test_in_progress_requires_started_at(self):
        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "status": WorkOrder.Status.IN_PROGRESS,
                "started_at": None,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_completed_requires_completed_at(self):
        self.work_order.started_at = timezone.now()
        self.work_order.status = WorkOrder.Status.IN_PROGRESS
        self.work_order.save()

        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "status": WorkOrder.Status.COMPLETED,
                "completed_at": None,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_open_work_order_cannot_have_completed_at(self):
        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "status": WorkOrder.Status.OPEN,
                "completed_at": timezone.now().isoformat(),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_completed_at_cannot_be_before_started_at(self):
        started_at = timezone.now()
        completed_at = started_at - timedelta(hours=1)

        self.work_order.started_at = started_at
        self.work_order.status = WorkOrder.Status.IN_PROGRESS
        self.work_order.save()

        self.authenticate(self.technician_1)

        response = self.client.patch(
            reverse(
                "work-order-detail",
                kwargs={"pk": self.work_order.pk},
            ),
            {
                "status": WorkOrder.Status.COMPLETED,
                "completed_at": completed_at.isoformat(),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )