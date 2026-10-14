// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { WidgetPicker } from './WidgetPicker';
import { usePreferencesStore as store } from '@/stores/preferencesStore';
beforeEach(() => {
  localStorage.clear(); store.getState().load('user');
  HTMLDialogElement.prototype.showModal = vi.fn(function (this: HTMLDialogElement) { this.setAttribute('open', ''); });
  HTMLDialogElement.prototype.close = vi.fn(function (this: HTMLDialogElement) { this.removeAttribute('open'); });
  store.getState().openWidgets(true);
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); });
it('adds a supported widget and persists its selection', () => {
  render(<WidgetPicker />);
  fireEvent.click(screen.getByLabelText('Garanties < 30j'));
  fireEvent.click(screen.getByText('Enregistrer'));
  expect(store.getState().widgets).toContain('warranty');
  store.getState().load('user'); expect(store.getState().widgets).toContain('warranty');
});
it('cancels without changing configuration', () => {
  render(<WidgetPicker />); fireEvent.click(screen.getByLabelText('Garanties < 30j'));
  fireEvent.click(screen.getByText('Annuler'));
  expect(store.getState().widgets).not.toContain('warranty');
});
it('reports storage failures and keeps the dialog open', () => {
  render(<WidgetPicker />);
  vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error(); });
  fireEvent.click(screen.getByText('Enregistrer'));
  expect(screen.getByRole('alert')).toBeTruthy(); expect(store.getState().widgetDialog).toBe(true);
});
