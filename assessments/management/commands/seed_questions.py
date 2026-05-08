from django.core.management.base import BaseCommand

from assessments.models import Domain, Question


DOMAINS = [
    (
        "Access Control",
        "Identity governance, authentication, authorization, privileged access, and access review practices.",
        1.1,
    ),
    (
        "Data Protection",
        "Data inventory, encryption, privacy, retention, backup, and secure handling controls.",
        1.2,
    ),
    (
        "Incident Response",
        "Preparation, detection handoff, response planning, communications, and lessons learned.",
        1.0,
    ),
    (
        "Security Operations",
        "Monitoring, vulnerability management, endpoint protection, logging, and baseline security operations.",
        1.1,
    ),
    (
        "Third-Party Risk",
        "Vendor inventory, contractual protections, external dependencies, and supplier assurance.",
        0.9,
    ),
    (
        "Compliance & Governance",
        "Risk governance, policy, audit readiness, regulatory obligations, and executive oversight.",
        1.0,
    ),
]

QUESTIONS = {
    "Access Control": [
        ("Does the target maintain an inventory of user, service, and privileged accounts?", "NIST CSF PR.AA-1", 1.0),
        ("Are identities proofed, issued, managed, verified, revoked, and audited for all workforce users?", "NIST CSF PR.AA-1", 1.0),
        ("Is multi-factor authentication enforced for remote access, administrators, and critical applications?", "NIST CSF PR.AA-2", 1.3),
        ("Are privileged access rights reviewed at least quarterly?", "NIST CSF PR.AA-5", 1.2),
        ("Does the target follow least privilege and role-based access principles?", "NIST CSF PR.AA-6", 1.1),
        ("Are joiner, mover, and leaver access changes completed through a documented workflow?", "NIST CSF PR.AA-1", 1.0),
        ("Are shared accounts prohibited or tightly controlled with compensating monitoring?", "NIST CSF PR.AA-5", 0.9),
    ],
    "Data Protection": [
        ("Does the target maintain an inventory of all hardware and software assets?", "NIST CSF ID.AM-1", 1.2),
        ("Has the target classified sensitive data by type, owner, system, and regulatory obligation?", "NIST CSF ID.AM-5", 1.2),
        ("Is sensitive data encrypted in transit using modern protocols?", "NIST CSF PR.DS-2", 1.1),
        ("Is sensitive data encrypted at rest on servers, databases, backups, and endpoints?", "NIST CSF PR.DS-1", 1.2),
        ("Are backups tested regularly for restoration integrity and business recovery needs?", "NIST CSF PR.DS-11", 1.0),
        ("Are data retention and disposal schedules documented and enforced?", "NIST CSF PR.DS-6", 0.9),
        ("Are production data sets restricted from unauthorized use in development and testing?", "NIST CSF PR.DS-10", 1.0),
    ],
    "Incident Response": [
        ("Does the target maintain a documented incident response plan with defined roles and escalation paths?", "NIST CSF RS.MA-1", 1.2),
        ("Has the incident response plan been tested through tabletop exercises in the past 12 months?", "NIST CSF RS.AN-1", 1.1),
        ("Are legal, executive, communications, and business stakeholders included in response procedures?", "NIST CSF RS.CO-3", 1.0),
        ("Does the target retain forensic-ready logs for critical systems and security events?", "NIST CSF DE.CM-1", 1.0),
        ("Are incidents tracked through closure with lessons learned and corrective actions?", "NIST CSF RS.IM-1", 1.0),
        ("Are ransomware and business email compromise scenarios explicitly addressed?", "NIST CSF RS.MA-2", 1.0),
        ("Are breach notification obligations mapped by jurisdiction and customer contract?", "NIST CSF GV.OC-3", 0.9),
    ],
    "Security Operations": [
        ("Are endpoint detection and response tools deployed across servers and workstations?", "NIST CSF DE.CM-9", 1.1),
        ("Does the target run authenticated vulnerability scans on a regular cadence?", "NIST CSF ID.RA-1", 1.1),
        ("Are critical and high vulnerabilities remediated within documented SLA timelines?", "NIST CSF ID.RA-5", 1.2),
        ("Are security logs centralized, monitored, and reviewed for suspicious activity?", "NIST CSF DE.CM-1", 1.2),
        ("Is email protected with anti-phishing controls, SPF, DKIM, and DMARC?", "NIST CSF PR.IR-1", 0.9),
        ("Are cloud accounts configured against secure baselines and monitored for drift?", "NIST CSF PR.PS-1", 1.0),
        ("Is security awareness training delivered and tracked at least annually?", "NIST CSF PR.AT-1", 0.8),
    ],
    "Third-Party Risk": [
        ("Does the target maintain an inventory of third parties with access to data or critical systems?", "NIST CSF GV.SC-4", 1.2),
        ("Are vendor security reviews completed before onboarding material suppliers?", "NIST CSF GV.SC-6", 1.1),
        ("Do contracts require breach notification, data protection, audit rights, and security obligations?", "NIST CSF GV.SC-7", 1.1),
        ("Are high-risk vendors reassessed periodically based on risk tier?", "NIST CSF GV.SC-9", 1.0),
        ("Are outsourced IT, MSSP, cloud, and payroll dependencies mapped to critical business processes?", "NIST CSF ID.AM-4", 1.0),
        ("Does the target monitor vendor SOC 2 reports, pen tests, or equivalent assurance artifacts?", "NIST CSF GV.SC-8", 0.9),
    ],
    "Compliance & Governance": [
        ("Has leadership approved a cybersecurity risk management strategy?", "NIST CSF GV.RM-1", 1.1),
        ("Are cybersecurity roles, responsibilities, and accountability formally assigned?", "NIST CSF GV.RR-2", 1.0),
        ("Are cyber risks documented in an enterprise risk register with treatment decisions?", "NIST CSF GV.RM-4", 1.0),
        ("Are security policies reviewed and approved on a recurring basis?", "NIST CSF GV.PO-1", 0.9),
        ("Are regulatory and contractual cybersecurity requirements identified and tracked?", "NIST CSF GV.OC-3", 1.1),
        ("Has the target completed external audit, SOC 2, ISO 27001, HIPAA, PCI, or similar assurance work where relevant?", "NIST CSF GV.OV-3", 1.0),
        ("Are board or executive stakeholders briefed on cyber risk and remediation status?", "NIST CSF GV.OV-2", 0.9),
    ],
}


class Command(BaseCommand):
    help = "Seed NIST CSF-based cyber due diligence domains and questions."

    def handle(self, *args, **options):
        created_domains = 0
        created_questions = 0

        for name, description, weight in DOMAINS:
            _, created = Domain.objects.update_or_create(
                name=name,
                defaults={"description": description, "weight": weight},
            )
            created_domains += int(created)

        for domain_name, questions in QUESTIONS.items():
            domain = Domain.objects.get(name=domain_name)
            for text, reference, weight in questions:
                _, created = Question.objects.update_or_create(
                    domain=domain,
                    framework_reference=reference,
                    text=text,
                    defaults={"weight": weight},
                )
                created_questions += int(created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete. Created {created_domains} domains and {created_questions} questions."
            )
        )
