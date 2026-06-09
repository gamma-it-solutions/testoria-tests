from ui_core.Pages.BasePage import BasePage


class MilestonesPage(BasePage):
    """
    URL: /projects/{project_id}/milestones
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Milestone list
        self.milestone_rows = self.init_element('[class*="milestone-row"], [class*="milestone-item"], tbody tr')
        self.create_milestone_btn = self.init_element(
            'button:has-text("Create Milestone"), '
            'button:has-text("Add Milestone"), '
            'button:has-text("New Milestone")'
        )

        # Create / edit form (modal)
        self.form_name_input = self.init_element(
            '[role="dialog"] input[name="name"], '
            '[role="dialog"] input[placeholder*="name"], '
            '[role="dialog"] input[placeholder*="Name"], '
            '[class*="modal"] input[name="name"]'
        )
        self.form_description_input = self.init_element(
            '[role="dialog"] textarea[name="description"], '
            '[role="dialog"] textarea[placeholder*="description"], '
            '[class*="modal"] textarea'
        )
        self.form_due_date_input = self.init_element(
            '[role="dialog"] input[type="date"], '
            '[role="dialog"] input[name="due_date"], '
            '[class*="modal"] input[type="date"]'
        )
        self.form_save_btn = self.init_element(
            '[role="dialog"] button[type="submit"], '
            '[role="dialog"] button:has-text("Save"), '
            '[role="dialog"] button:has-text("Create"), '
            '[class*="modal"] button[type="submit"]'
        )

        # Row-level actions (first occurrence — tests create a single milestone)
        self.edit_btn = self.init_element(
            'button:has-text("Edit"), [aria-label*="edit"], [aria-label*="Edit"]'
        )
        self.delete_btn = self.init_element(
            'button:has-text("Delete"), [aria-label*="delete"], [aria-label*="Delete"]'
        )

        # Delete confirmation dialog
        self.confirm_delete_btn = self.init_element(
            '[role="dialog"] button:has-text("Delete"), '
            '[role="dialog"] button:has-text("Confirm"), '
            '[class*="modal"] button:has-text("Delete")'
        )

        # Notifications
        self.success_notification = self.init_element('[class*="success"], [role="alert"]')
