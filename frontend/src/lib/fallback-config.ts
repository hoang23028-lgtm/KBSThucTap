import type { PublicConfig } from "@/lib/types"

const courses = [
  ["Operating System", "Hệ điều hành"],
  ["Algorithm and Programming", "Thuật toán và Lập trình"],
  ["Program Design Methods", "Phương pháp Thiết kế Chương trình"],
  ["Discrete Mathematics", "Toán rời rạc"],
  ["Linear Algebra", "Đại số tuyến tính"],
  ["Basic Statistics", "Thống kê cơ bản"],
  ["Data Structures", "Cấu trúc dữ liệu"],
  ["Web Development", "Phát triển Web"],
  ["Calculus", "Giải tích"],
  ["Artificial Intelligence", "Trí tuệ nhân tạo"],
  ["Algorithm Design and Analysis", "Thiết kế và Phân tích Thuật toán"],
  ["Database Technology", "Công nghệ CSDL"],
  ["Object Oriented Programming", "Lập trình Hướng đối tượng"],
  ["Computer Networks", "Mạng máy tính"],
]

export const fallbackConfig: PublicConfig = {
  courses: courses.map(([key, label]) => ({
    key,
    label,
    min: 0,
    max: 100,
    step: 0.5,
    default: 75,
  })),
  majors: [
    ["DATA SCIENCE", "Khoa học Dữ liệu"],
    ["INTERNET OF THINGS", "Internet vạn vật (IoT)"],
    ["DATABASE TECHNOLOGY", "Công nghệ Cơ sở dữ liệu"],
    ["INTELLIGENT SYSTEM", "Hệ thống Thông minh"],
    ["GAME TECHNOLOGY", "Công nghệ Game"],
    ["NETWORK TECHNOLOGY", "Công nghệ Mạng"],
    ["SOFTWARE ENGINEERING", "Kỹ thuật Phần mềm"],
  ].map(([key, label]) => ({ key, label })),
  weights: { ai: 0.4, expert: 0.6 },
}
