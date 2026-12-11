export const site = {
  name: 'Andrii Shylenko',
  title: 'Andrii Shylenko - Technical Venture Builder',
  description:
    'Technical venture builder and founder working across energy, robotics and engineering software. Building GridPass, LabWired, KernelCAD and Komatachi.',
  url: 'https://shylenko.com',
  email: 'andrii@shylenko.com',
  avatar: '/images/logoAS_blue_white.png',
  nav: [
    { href: '/', label: 'Home' },
    { href: '/projects/', label: 'Ventures' },
    { href: '/about/', label: 'About' },
    { href: '/cv/', label: 'CV' }
  ],
  socials: [
    { href: 'https://github.com/w1ne', label: 'GitHub' },
    { href: 'https://www.linkedin.com/in/shylenko/', label: 'LinkedIn' },
    { href: 'https://twitter.com/AndriiShylenko', label: 'Twitter' },
    { href: 'mailto:andrii@shylenko.com', label: 'Email' }
  ]
} as const;
