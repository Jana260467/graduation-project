**Subject:** AI Examiner project – network setup for two DGX Spark computers (meeting Wed 6 Jan?)

Dear IT team,

Our graduation project uses two NVIDIA DGX Spark computers in ____ (room). To make them reachable on the lab
network we would like to ask for the items in the attached form (`docs/it-agreement.md`):

- fixed addresses (DHCP reservations) and DNS names `spark-1` and `spark-2` — MAC addresses: ____ / ____
- accounts for 4 students and the tech lead (SSH with keys)
- LAN-only ports: 22, 8000, 9000, 7880, 7881, 7882/udp (no access from the internet)
- outbound HTTPS for updates, container images (nvcr.io, Docker Hub) and model downloads (huggingface.co)
- an approved, encrypted backup target for audio and the session database
- your support hours and maintenance window

Could we meet on **Wednesday 6 January** (any time before 13:00) and have your written confirmation afterwards?
If the addresses could be reserved by **Monday 4 January**, it would unblock our setup.

Thank you,
____ (Student 4) and ____ (Student 3), AI Examiner team
