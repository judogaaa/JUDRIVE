import { createContext } from 'react'
import type { TranslationKey } from './keys'
import { LOCALE_LABELS, SUPPORTED_LOCALES, type LocaleCode } from './translations'

export type I18nContextValue = {
  locale: LocaleCode
  setLocale: (code: LocaleCode) => void
  t: (key: TranslationKey, params?: Record<string, string | number>) => string
  locales: typeof SUPPORTED_LOCALES
  localeLabels: typeof LOCALE_LABELS
}

export const I18nContext = createContext<I18nContextValue | null>(null)
