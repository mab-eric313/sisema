import { toast } from "sonner"

const useCustomToast = (locale: "en" | "id" = "en") => {
  const showSuccessToast = (description: string) => {
    toast.success(locale === "id" ? "Berhasil" : "Success!", {
      description,
    })
  }

  const showErrorToast = (description: string) => {
    toast.error(locale === "id" ? "Gagal" : "Something went wrong!", {
      description,
    })
  }

  return { showSuccessToast, showErrorToast }
}

export default useCustomToast
