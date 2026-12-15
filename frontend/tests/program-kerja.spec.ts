import { expect, type Page, test } from "@playwright/test"
import type { ProgramKerjaResponse } from "../src/client"

test.use({ storageState: { cookies: [], origins: [] } })

const program: ProgramKerjaResponse = {
  id: 1,
  nama: "Rapat Kerja Senat",
  id_unit: 1,
  id_periode_kepengurusan: 1,
  tanggal_mulai: "2026-12-15T08:00:00.000Z",
  tanggal_berakhir: "2026-12-15T12:00:00.000Z",
  status: "rencana",
  tujuan: "Menetapkan agenda tahunan",
  deskripsi: "Rapat lintas unit",
}

async function mockProgramKerja(
  page: Page,
  role: string,
  permissions: string[],
  initialPrograms = [program],
) {
  let programs = initialPrograms
  const writes: Record<string, unknown>[] = []
  const errors: string[] = []
  let listUnavailable = false
  let deleteConflict = false
  let nextId = Math.max(0, ...programs.map(({ id }) => id)) + 1

  page.on("pageerror", (error) => errors.push(error.message))
  await page.addInitScript(() =>
    localStorage.setItem("access_token", "proker-test"),
  )
  await page.route("**/api/v1/**", async (route) => {
    const request = route.request()
    const path = new URL(request.url()).pathname
    const method = request.method()

    if (path === "/api/v1/user/me") {
      return route.fulfill({
        json: { email: "pengurus@example.test", full_name: "Pengurus Senat" },
      })
    }
    if (path === "/api/v1/manajemen-rbac/me") {
      const rules = [
        { nama: "PROGRAM_KERJA", role_nama: role, permission: permissions },
      ]
      if (role === "SEKJ") {
        rules.push(
          { nama: "KEUANGAN", role_nama: role, permission: ["READ"] },
          { nama: "EVALUASI", role_nama: role, permission: ["READ"] },
        )
      }
      return route.fulfill({
        json: { data: rules, count: rules.length },
      })
    }
    if (path === "/api/v1/anggaran/") {
      return route.fulfill({
        json: {
          data: [
            {
              id: 1,
              id_program_kerja: 1,
              tahun_anggaran: 2026,
              total_anggaran: 1000,
              status: "diajukan",
            },
          ],
          count: 1,
        },
      })
    }
    if (path === "/api/v1/evaluasi/") {
      return route.fulfill({
        json: {
          data: [
            {
              id: 1,
              id_program_kerja: 1,
              id_user: "evaluator",
              tanggal: program.tanggal_mulai,
              capaian: "Agenda disepakati",
              nilai: "baik",
            },
          ],
          count: 1,
        },
      })
    }
    if (path === "/api/v1/user/") {
      return route.fulfill({ json: { data: [], count: 0 } })
    }
    if (path === "/api/v1/program-kerja/options") {
      return route.fulfill({
        json: {
          units: [
            { id: 1, nama: "Sekretariat" },
            { id: 2, nama: "Komisi II" },
          ],
          periode_kepengurusan: [
            { id: 1, tahun_mulai: 2026, tahun_berakhir: 2027 },
            { id: 2, tahun_mulai: 2025, tahun_berakhir: 2026 },
          ],
        },
      })
    }
    if (path === "/api/v1/program-kerja/" && method === "GET") {
      if (listUnavailable)
        return route.fulfill({ status: 503, json: { detail: "Unavailable" } })
      return route.fulfill({ json: { data: programs, count: programs.length } })
    }
    if (path === "/api/v1/program-kerja/" && method === "POST") {
      const body = request.postDataJSON()
      writes.push(body)
      const created = { ...body, id: nextId++ }
      programs = [...programs, created]
      return route.fulfill({ json: created })
    }

    const match = path.match(/^\/api\/v1\/program-kerja\/(\d+)$/)
    if (match && method === "PATCH") {
      const body = request.postDataJSON()
      writes.push(body)
      const id = Number(match[1])
      programs = programs.map((item) =>
        item.id === id ? { ...item, ...body } : item,
      )
      return route.fulfill({ json: programs.find((item) => item.id === id) })
    }
    if (match && method === "DELETE") {
      if (deleteConflict)
        return route.fulfill({ status: 409, json: { detail: "Data terkait" } })
      programs = programs.filter((item) => item.id !== Number(match[1]))
      return route.fulfill({ json: { message: "Program kerja dihapus" } })
    }
    return route.fulfill({
      status: 403,
      json: { detail: "Di luar izin pengujian" },
    })
  })

  return {
    writes,
    errors,
    setDeleteConflict: (value: boolean) => {
      deleteConflict = value
    },
    setListUnavailable: (value: boolean) => {
      listUnavailable = value
    },
  }
}

test("CRUD, validasi, dan penanganan konflik hapus", async ({ page }) => {
  const api = await mockProgramKerja(page, "SEKJ", [
    "CREATE",
    "READ",
    "UPDATE",
    "DELETE",
  ])
  await page.goto("/")
  await page.getByRole("link", { name: "Program Kerja" }).click()
  await page.getByRole("button", { name: "Tambah Program Kerja" }).click()
  const dialog = page.getByRole("dialog")
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(dialog.getByText("Nama program kerja wajib diisi")).toBeVisible()
  await dialog.getByLabel("Nama Program Kerja").fill("Forum Kerja Komisi")
  await dialog.getByRole("combobox", { name: "Unit", exact: true }).click()
  await page.getByRole("option", { name: "Komisi II" }).click()
  await dialog.getByRole("combobox", { name: "Periode Kepengurusan" }).click()
  await page.getByRole("option", { name: "2026–2027" }).click()
  await dialog.getByLabel("Tanggal Mulai").fill("2026-12-16T10:00")
  await dialog.getByLabel("Tanggal Berakhir").fill("2026-12-16T10:00")
  await dialog.getByLabel("Tujuan").fill("Meninjau agenda komisi")
  await dialog.getByLabel("Deskripsi").fill("Agenda awal")
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(
    dialog.getByText("Tanggal berakhir harus setelah tanggal mulai"),
  ).toBeVisible()
  expect(api.writes).toHaveLength(0)
  await dialog.getByLabel("Tanggal Berakhir").fill("2026-12-16T12:00")
  await dialog.getByRole("combobox", { name: "Status" }).click()
  await page.getByRole("option", { name: "Berjalan" }).click()
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(
    page.getByText("Forum Kerja Komisi", { exact: true }),
  ).toBeVisible()
  expect(api.writes[0]).toMatchObject({
    id_unit: 2,
    id_periode_kepengurusan: 1,
    status: "berjalan",
  })

  const actions = page.getByRole("button", {
    name: "Aksi untuk Forum Kerja Komisi",
  })
  await actions.focus()
  await actions.press("Enter")
  await page.getByRole("menuitem", { name: "Lihat Detail" }).press("Enter")
  await expect(dialog.getByText("Meninjau agenda komisi")).toBeVisible()
  await page.keyboard.press("Escape")
  await expect(dialog).toHaveCount(0)
  await expect(actions).toBeFocused()

  await actions.click()
  await page.getByRole("menuitem", { name: "Edit" }).click()
  await expect(dialog.getByLabel("Tujuan")).toHaveValue(
    "Meninjau agenda komisi",
  )
  await dialog.getByLabel("Deskripsi").clear()
  await dialog.getByLabel("Tujuan").fill("Menyepakati agenda komisi")
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(dialog).toHaveCount(0)
  expect(api.writes[1]).toEqual({
    deskripsi: "",
    tujuan: "Menyepakati agenda komisi",
  })

  api.setDeleteConflict(true)
  await actions.click()
  await page.getByRole("menuitem", { name: "Hapus" }).click()
  await dialog.getByRole("button", { name: "Hapus", exact: true }).click()
  await expect(
    page.getByText(
      "Program kerja masih memiliki data terkait dan tidak dapat dihapus",
    ),
  ).toBeVisible()
  await dialog.getByRole("button", { name: "Batal" }).click()
  await expect(actions).toBeVisible()
  api.setDeleteConflict(false)
  await actions.click()
  await page.getByRole("menuitem", { name: "Hapus" }).click()
  await dialog.getByRole("button", { name: "Hapus", exact: true }).click()
  await expect(actions).toHaveCount(0)

  await page.setViewportSize({ width: 375, height: 750 })
  await page.getByRole("button", { name: "Tambah Program Kerja" }).click()
  expect(
    await dialog.evaluate(
      (element) => element.scrollWidth <= element.clientWidth,
    ),
  ).toBe(true)
  await dialog.getByRole("button", { name: "Batal" }).click()
  await expect(dialog).toHaveCount(0)
  expect(api.errors).toEqual([])
})

test("filter, paginasi, dan akses baca KASEMA di ponsel", async ({ page }) => {
  const api = await mockProgramKerja(
    page,
    "KASEMA",
    ["READ", "UPDATE"],
    [
      program,
      ...Array.from(
        { length: 12 },
        (_, i): ProgramKerjaResponse => ({
          ...program,
          id: i + 2,
          nama: `Pengawasan ${i + 1}`,
          id_unit: 2,
          id_periode_kepengurusan: 2,
          status: "berjalan",
        }),
      ),
    ],
  )
  await page.setViewportSize({ width: 375, height: 750 })
  await page.goto("/program-kerja")
  const root = page.locator("html")
  await expect(root).toHaveClass(/dark/)
  await page
    .getByRole("button", { name: /Collapse Sidebar|Open Sidebar/ })
    .click()
  await page.getByTestId("theme-button").click()
  await page.getByTestId("light-mode").click()
  await expect(root).not.toHaveClass(/dark/)
  await page
    .getByRole("dialog", { name: "Sidebar" })
    .getByRole("link", { name: "Program Kerja" })
    .click()
  await expect(
    page.getByRole("heading", { name: "Program Kerja" }),
  ).toBeVisible()
  expect(
    await root.evaluate(
      (element) => element.scrollWidth <= element.clientWidth,
    ),
  ).toBe(true)

  await page.getByRole("button", { name: "Halaman terakhir" }).click()
  await expect(
    page.getByText("Menampilkan 11–13 dari 13 program kerja"),
  ).toBeVisible()
  await page.getByRole("button", { name: "Halaman sebelumnya" }).click()
  await page.getByRole("button", { name: "Halaman berikutnya" }).click()
  await page.getByRole("button", { name: "Halaman pertama" }).click()
  await page.getByRole("combobox", { name: "Baris per halaman" }).click()
  await page.getByRole("option", { name: "5", exact: true }).click()
  await expect(
    page.getByText("Menampilkan 1–5 dari 13 program kerja"),
  ).toBeVisible()

  await page.getByRole("combobox", { name: "Unit", exact: true }).click()
  await page.getByRole("option", { name: "Sekretariat" }).click()
  await page.getByRole("combobox", { name: "Periode", exact: true }).click()
  await page.getByRole("option", { name: "2026–2027" }).click()
  await page.getByRole("combobox", { name: "Status", exact: true }).click()
  await page.getByRole("option", { name: "Rencana" }).click()
  await expect(page.getByText(program.nama, { exact: true })).toBeVisible()
  await page.getByRole("searchbox", { name: "Cari Nama" }).fill("Tidak cocok")
  await expect(page.getByText("Tidak ada program yang cocok")).toBeVisible()
  await page.getByRole("button", { name: "Reset Filter" }).click()
  await page.getByRole("searchbox", { name: "Cari Nama" }).fill("rapat")
  await expect(
    page.getByRole("button", { name: "Tambah Program Kerja" }),
  ).toHaveCount(0)
  await page.getByRole("button", { name: `Aksi untuk ${program.nama}` }).click()
  await expect(page.getByRole("menuitem", { name: "Edit" })).toHaveCount(0)
  await expect(page.getByRole("menuitem", { name: "Hapus" })).toHaveCount(0)
  await page.getByRole("menuitem", { name: "Lihat Detail" }).click()
  await expect(page.getByRole("dialog").getByText("2026–2027")).toBeVisible()
  await page.getByRole("button", { name: "Tutup" }).click()
  await expect(page.getByRole("dialog")).toHaveCount(0)
  await expect(page).toHaveURL(/\/program-kerja$/)
  expect(api.errors).toEqual([])
})

test("menolak akses langsung tanpa izin READ", async ({ page }) => {
  await mockProgramKerja(page, "KOM1", [])
  await page.goto("/program-kerja")
  await expect(page).toHaveURL(/\/$/)
  await expect(page.getByRole("link", { name: "Program Kerja" })).toHaveCount(0)
})

test("nama hasil edit digunakan kembali di Keuangan dan Evaluasi", async ({
  page,
}) => {
  await mockProgramKerja(page, "SEKJ", ["READ", "UPDATE"])
  await page.goto("/keuangan")
  await expect(page.getByRole("cell", { name: program.nama })).toBeVisible()
  await page.getByRole("link", { name: "Evaluasi" }).click()
  await expect(page.getByRole("cell", { name: program.nama })).toBeVisible()
  await page.getByRole("link", { name: "Program Kerja" }).click()
  await page.getByRole("button", { name: `Aksi untuk ${program.nama}` }).click()
  await page.getByRole("menuitem", { name: "Edit" }).click()
  const dialog = page.getByRole("dialog")
  await dialog.getByLabel("Nama Program Kerja").fill("Rapat Koordinasi Senat")
  await dialog.getByRole("button", { name: "Simpan" }).click()
  await expect(
    page.getByText("Rapat Koordinasi Senat", { exact: true }),
  ).toBeVisible()

  for (const module of ["Keuangan", "Evaluasi"]) {
    await page.getByRole("link", { name: module }).click()
    await expect(
      page.getByRole("cell", { name: "Rapat Koordinasi Senat" }),
    ).toBeVisible()
  }
})

test("menampilkan loading, error yang dapat dicoba ulang, dan daftar kosong", async ({
  page,
}) => {
  const api = await mockProgramKerja(page, "BPI", ["READ"], [])
  api.setListUnavailable(true)
  await page.goto("/program-kerja")
  await expect(
    page.getByText("Memuat program kerja", { exact: true }),
  ).toBeAttached()
  await expect(
    page.getByText("Data program kerja tidak dapat dimuat.", { exact: false }),
  ).toBeVisible({ timeout: 20_000 })
  api.setListUnavailable(false)
  await page.getByRole("button", { name: "Coba Lagi" }).click()
  await expect(
    page.getByRole("heading", { name: "Belum ada program kerja" }),
  ).toBeVisible()
})
