import { getContext } from 'svelte';
import { useTinyRouter } from 'svelte-tiny-router';
import { user } from './user.svelte.js';

export const draftContext = Symbol('form draft');

async function store(mode, operation) {
    const db = await new Promise((resolve, reject) => {
        const request = indexedDB.open('thegatherer-drafts', 1);
        request.onupgradeneeded = () => request.result.createObjectStore('forms');
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
    });
    try {
        return await new Promise((resolve, reject) => {
            const transaction = db.transaction('forms', mode);
            const request = operation(transaction.objectStore('forms'));
            transaction.oncomplete = () => resolve(request.result);
            transaction.onabort = () => reject(transaction.error);
        });
    } finally {
        db.close();
    }
}

export function formDraft(scope, { load, capture, restore, fields = true } = {}) {
    const overlay = getContext(draftContext);
    const router = useTinyRouter();
    const key = JSON.stringify([user.id, ...scope]);
    let form;
    const draft = $state({ busy: false, error: '', hasDraft: false, inOverlay: !!overlay,
        attach, submit, clear, update, saveAndExit, discard });

    function controls() {
        return form.querySelectorAll('input:not([type=file]):not([type=hidden]), textarea, select');
    }

    function attach(node) {
        form = node;
        const unregister = overlay?.register(draft);
        draft.busy = true;
        node.inert = true;
        initialize(node);
        return { destroy() {
            form = null;
            unregister?.();
        } };
    }

    async function initialize(node) {
        try {
            await load?.();
            const saved = await store('readonly', forms => forms.get(key));
            if (!saved || form !== node) return;
            if (fields) controls().forEach((control, index) => {
                if (saved.values[index] === undefined) return;
                control.value = saved.values[index];
                control.dispatchEvent(new Event('input', { bubbles: true }));
            });
            restore?.(saved.extra);
            draft.hasDraft = true;
        } catch {
            draft.error = 'Could not load the form draft.';
        } finally {
            node.inert = false;
            draft.busy = false;
        }
    }

    function submit(handler) {
        return async event => {
            event.preventDefault();
            if (draft.busy) return;
            draft.busy = true;
            draft.error = '';
            try {
                await handler(event);
            } finally {
                draft.busy = false;
            }
        };
    }

    async function update() {
        const values = fields ? Array.from(controls(), control => control.value) : [];
        const saved = { values, extra: capture?.() };
        await store('readwrite', forms => forms.put(saved, key));
        draft.hasDraft = true;
    }

    async function clear() {
        try {
            await store('readwrite', forms => forms.delete(key));
            draft.hasDraft = false;
            return true;
        } catch {
            draft.error = 'Could not remove the form draft.';
            console.warn(draft.error);
            return false;
        }
    }

    function exit(event) {
        if (overlay) overlay.close(event);
        else router.navigate('/');
    }

    async function saveAndExit(event) {
        if (draft.busy) return;
        draft.busy = true;
        draft.error = '';
        try {
            await update();
            exit(event);
        } catch {
            draft.error = 'Could not save the form draft in this browser.';
        } finally {
            draft.busy = false;
        }
    }

    async function discard(event) {
        if (draft.busy) return;
        draft.busy = true;
        try {
            if (await clear()) exit(event);
        } finally {
            draft.busy = false;
        }
    }

    return draft;
}
