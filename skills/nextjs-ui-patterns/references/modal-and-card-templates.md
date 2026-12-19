# Modal, Card & Infinite List Templates

## 1. Reusable `BottomSheetModal.tsx`

```tsx
"use client";

import React, { useState, useEffect, useCallback } from "react";
import { createPortal } from "react-dom";
import { X } from "lucide-react";

interface BottomSheetModalProps {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
  leadingAction?: React.ReactNode;
  maxWidthClass?: string;
}

export const BottomSheetModal: React.FC<BottomSheetModalProps> = ({
  isOpen,
  onClose,
  title,
  children,
  footer,
  leadingAction,
  maxWidthClass = "max-w-[440px]",
}) => {
  const [mounted, setMounted] = useState(false);
  const [isClosing, setIsClosing] = useState(false);

  useEffect(() => setMounted(true), []);

  useEffect(() => {
    if (isOpen) setIsClosing(false);
  }, [isOpen]);

  const handleClose = useCallback(() => {
    if (isClosing) return;
    setIsClosing(true);
    setTimeout(() => {
      setIsClosing(false);
      onClose();
    }, 240);
  }, [isClosing, onClose]);

  useEffect(() => {
    if (!isOpen) return;
    document.body.style.overflow = "hidden";
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") handleClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      document.body.style.overflow = "";
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [isOpen, handleClose]);

  if (!mounted || !isOpen) return null;

  return createPortal(
    <>
      <div
        className={`fixed inset-0 bg-black/60 backdrop-blur-sm z-[80] transition-opacity ${
          isClosing ? "animate-fade-out-backdrop" : "animate-fade-in-backdrop"
        }`}
        onClick={handleClose}
        aria-hidden="true"
      />
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className={`fixed inset-x-0 bottom-0 z-[80] mx-auto ${maxWidthClass} w-full flex flex-col h-auto max-h-[85vh] bg-[var(--bg-card)] border-t border-[var(--border-hairline)] rounded-t-3xl shadow-2xl overflow-hidden ${
          isClosing ? "animate-slide-down-sheet" : "animate-slide-up-sheet"
        }`}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Drag handle */}
        <div className="w-10 h-1 bg-[var(--border-hairline)] rounded-full mx-auto mt-2.5 mb-1 shrink-0" />

        {/* Divider-less Header: Top-start circular X + Centered title */}
        <div className="relative flex items-center justify-between px-4 py-3 shrink-0">
          <button
            type="button"
            onClick={handleClose}
            className="w-7 h-7 rounded-full bg-[var(--bg-card-secondary)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] border border-[var(--border-hairline)] flex items-center justify-center shadow-sm active:scale-95 transition-all z-10"
            aria-label="Close"
          >
            <X size={15} strokeWidth={2.6} />
          </button>

          <h3 className="text-sm font-bold text-[var(--text-primary)] text-center flex-1 truncate px-2">
            {title}
          </h3>

          <div className="min-w-[28px] flex items-center justify-end">
            {leadingAction}
          </div>
        </div>

        {/* Scrollable Body */}
        <div className="flex-1 overflow-y-auto px-3 pb-3">{children}</div>

        {/* Optional Footer CTA */}
        {footer && (
          <div className="p-3 border-t border-[var(--border-hairline)] bg-[var(--bg-card)] shrink-0">
            {footer}
          </div>
        )}
      </div>
    </>,
    document.body
  );
};
```

## 2. Reusable `CenterDialog.tsx`

```tsx
"use client";

import React, { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { X } from "lucide-react";

interface CenterDialogProps {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
  maxWidthClass?: string;
}

export const CenterDialog: React.FC<CenterDialogProps> = ({
  isOpen,
  onClose,
  title,
  children,
  maxWidthClass = "max-w-[400px]",
}) => {
  const [mounted, setMounted] = useState(false);

  useEffect(() => setMounted(true), []);

  useEffect(() => {
    if (!isOpen) return;
    document.body.style.overflow = "hidden";
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      document.body.style.overflow = "";
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [isOpen, onClose]);

  if (!mounted || !isOpen) return null;

  return createPortal(
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/65 backdrop-blur-sm animate-in fade-in duration-200"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className={`relative w-full ${maxWidthClass} max-h-[88vh] overflow-y-auto bg-[var(--bg-card)] border border-[var(--border-hairline)] rounded-2xl p-5 shadow-2xl animate-in zoom-in-95 duration-200`}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2 min-w-0">
            <span className="w-2.5 h-2.5 rounded-full bg-[var(--color-primary)] shrink-0" />
            <h2 className="text-sm font-bold text-[var(--text-primary)] truncate">{title}</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="w-7 h-7 rounded-full bg-[var(--bg-card-secondary)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] border border-[var(--border-hairline)] flex items-center justify-center transition-colors shrink-0"
            aria-label="Close"
          >
            <X size={15} />
          </button>
        </div>
        {children}
      </div>
    </div>,
    document.body
  );
};
```

## 3. Minimal-Text `ListItemCard.tsx` + `ListItemSkeleton`

```tsx
"use client";

import React from "react";
import Link from "next/link";

interface ListItemCardProps {
  href: string;
  title: string;
  subtitle: React.ReactNode;
  thumbnail?: React.ReactNode;
  actionButton?: React.ReactNode;
  isActive?: boolean;
}

export const ListItemCard: React.FC<ListItemCardProps> = ({
  href,
  title,
  subtitle,
  thumbnail,
  actionButton,
  isActive = false,
}) => (
  <div
    className={`group flex items-center justify-between p-3 rounded-2xl border transition-all duration-200 active:scale-[0.99] ${
      isActive
        ? "border-[var(--color-primary)] bg-[var(--color-primary-container)]"
        : "border-[var(--border-hairline)] bg-[var(--bg-card)] hover:border-[var(--color-primary-border)]"
    }`}
  >
    <Link href={href} className="flex items-center gap-3 min-w-0 flex-1 no-underline">
      {thumbnail && (
        <div className="w-11 h-11 rounded-xl bg-[var(--bg-card-secondary)] border border-[var(--border-hairline)] flex items-center justify-center shrink-0 overflow-hidden">
          {thumbnail}
        </div>
      )}
      <div className="min-w-0 flex-1">
        <strong className="text-[13.5px] font-bold text-[var(--text-primary)] truncate block leading-tight">
          {title}
        </strong>
        <div className="flex items-center gap-3 text-[11.5px] text-[var(--text-secondary)] mt-1 truncate">
          {subtitle}
        </div>
      </div>
    </Link>
    {actionButton && (
      <div className="shrink-0 ms-1.5" onClick={(e) => e.stopPropagation()}>
        {actionButton}
      </div>
    )}
  </div>
);

export const ListItemSkeleton: React.FC = () => (
  <div className="bg-[var(--bg-card)] border border-[var(--border-hairline)] flex items-center justify-between p-3 rounded-2xl animate-pulse">
    <div className="flex items-center gap-3 min-w-0 flex-1">
      <div className="w-11 h-11 rounded-xl bg-[var(--bg-card-secondary)] shrink-0" />
      <div className="flex-1 space-y-2 min-w-0">
        <div className="w-3/5 h-4 bg-[var(--bg-card-secondary)] rounded" />
        <div className="w-2/5 h-3 bg-[var(--bg-card-secondary)] rounded" />
      </div>
    </div>
    <div className="w-9 h-9 rounded-full bg-[var(--bg-card-secondary)] shrink-0 ms-2" />
  </div>
);
```

## 4. Generic `useInfiniteList.ts` Hook

```ts
"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import { PaginatedResponse } from "@/types/api";

interface UseInfiniteListOptions<T, P extends Record<string, string | number | boolean | undefined>> {
  fetcher: (params: P & { page: number; page_size: number }) => Promise<PaginatedResponse<T>>;
  filters: P;
  pageSize?: number;
  initialData?: PaginatedResponse<T> | null;
}

export function useInfiniteList<T, P extends Record<string, string | number | boolean | undefined>>({
  fetcher,
  filters,
  pageSize = 20,
  initialData,
}: UseInfiniteListOptions<T, P>) {
  const [items, setItems] = useState<T[]>(() => initialData?.results || []);
  const [totalCount, setTotalCount] = useState<number>(() => initialData?.count || 0);
  const [page, setPage] = useState<number>(1);
  const [hasNextPage, setHasNextPage] = useState<boolean>(() =>
    initialData ? Boolean(initialData.next) : true
  );
  const [isLoading, setIsLoading] = useState<boolean>(() => !initialData);
  const [isFetchingNextPage, setIsFetchingNextPage] = useState<boolean>(false);
  const [isError, setIsError] = useState<boolean>(false);
  const isInitialMountRef = useRef<boolean>(true);
  const filtersKey = JSON.stringify(filters);

  useEffect(() => {
    if (isInitialMountRef.current && initialData) {
      isInitialMountRef.current = false;
      return;
    }
    isInitialMountRef.current = false;

    let cancelled = false;
    setIsLoading(true);
    setIsError(false);
    setPage(1);

    fetcher({ ...filters, page: 1, page_size: pageSize })
      .then((res) => {
        if (cancelled) return;
        setItems(res.results || []);
        setTotalCount(res.count || 0);
        setHasNextPage(Boolean(res.next));
      })
      .catch(() => {
        if (!cancelled) setIsError(true);
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false);
      });

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filtersKey, pageSize]);

  const fetchNextPage = useCallback(async () => {
    if (!hasNextPage || isFetchingNextPage || isLoading) return;
    setIsFetchingNextPage(true);
    const nextPage = page + 1;
    try {
      const res = await fetcher({ ...filters, page: nextPage, page_size: pageSize });
      setItems((prev) => [...prev, ...(res.results || [])]);
      setPage(nextPage);
      setHasNextPage(Boolean(res.next));
      setTotalCount(res.count || 0);
    } finally {
      setIsFetchingNextPage(false);
    }
  }, [hasNextPage, isFetchingNextPage, isLoading, page, pageSize, fetcher, filters]);

  return { items, totalCount, isLoading, isFetchingNextPage, hasNextPage, isError, fetchNextPage };
}
```
