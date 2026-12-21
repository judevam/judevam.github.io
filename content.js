const CONTENT = {

  // ---- Header / Hero ----
  eyebrow: "Project Portfolio",
  name: "Jude Vamenta",
  role: "BS Mechanical Engineering, Minor in Music Engineering",
  tagline: "Tufts University '27. Incoming at LEGO this spring.",

  // photo for the homepage.
  photo: "me.JPG",

  status: "Open to entry-level roles — Summer 2027",

  // resume — put a PDF
  resumeUrl: "Jude Vamenta Resume 2026.pdf", // must be a PDF — the resume page embeds it directly in the browser

  // ---- About ----
  about: `A senior mechanical engineering student working across design, 
  controls, robotics, and mechatronics, with a minor in music engineering 
  focused on electronic instrument design.
  
  Outside of engineering, I love to hike, play saxophone, piano & guitar, and compete on the club soccer team.`,

  location: "Somerville, MA",

  // ---- Projects ----
  // Projects now live in the projects/ folder (one folder + project.md each) and are
  // added to CONTENT.projects by projects.generated.js. Run update.bat to rebuild.
  projects: [],

  // ---- Skills ----
  // Group however makes sense for your field
  skills: [
    { category: "Robotics & Controls", items: ["PD / PID Control", "Computer Vision (OpenCV, ArUco)", "Q-learning", "State Machines", "On-device LLMs"] },
    { category: "Programming", items: ["Python", "MicroPython", "C++", "MATLAB", "LabVIEW"] },
    { category: "Embedded & Communication", items: ["ESP32", "Arduino", "MQTT", "ESP-NOW", "Servos, IMUs, Sensors"] },
    { category: "Design & CAD", items: ["SolidWorks", "Onshape", "COMSOL"] },
    { category: "Electronics & PCB", items: ["KiCad", "PCB Design"] },
    { category: "Fabrication", items: ["3D Printing", "Laser Cutting", "Drill Press, Lathe, Mill"] }
  ],

  // ---- Contact ----
  email: "judevamenta@gmail.com",
  links: [
    { label: "GitHub", url: "https://github.com/judevam" },
    { label: "LinkedIn", url: "https://linkedin.com/in/judevamenta/" }
  ],

  // ---- SEO / link previews ----
  // This controls how your site looks when shared on LinkedIn, Slack, iMessage, etc.
  // Note: some of this (below) also needs to be set directly in index.html's <head> —
  // see the comments there — because social media preview bots don't run JavaScript.
  seo: {
    description: "Engineering portfolio showcasing projects, skills, and experience.",
    previewImage: "" // optional: filename or URL of an image shown in link previews (e.g. "preview.jpg")
  }
};
