<script>
    import { post } from '../lib/api.svelte';
    let { caption = 'Upload file', target, onUpload = f => {} } = $props();
    let files = $state([]);
    let description = $state(null);
    let dateMode = $state('upload');
    let defaultDate = $state('');
    let status = $state('');
    let submitting = $state(false);
    let fileInput = $state();

    function handleFileChange(event) {
      for (const file of event.currentTarget.files) {
        files.push({file, overrideDate: false, date: ''});
      }
      event.currentTarget.value = '';
    }

    async function onsubmit(event) {
      event.preventDefault();
      if (submitting || !files.length) return;
      submitting = true;
      status = '';
      let changedSample;

      try {
        while (files.length) {
          const { file, overrideDate, date } = files[0];
          const formData = new FormData();
          formData.append('file', file);
          formData.append('description', description);
          const uploadDate = overrideDate ? date : (dateMode === 'selected' ? defaultDate : '');
          if (uploadDate) formData.append('upload_date', `${uploadDate}T00:00:00`);

          const response = await post(target, formData);
          if (!response.ok) throw new Error(`Upload failed for ${file.name} (${response.status})`);
          changedSample = await response.json();
          files = files.slice(1);
        }
      } catch (error) {
        status = error instanceof Error ? error.message : 'Upload failed.';
      } finally {
        submitting = false;
        if (changedSample) onUpload(changedSample, !files.length);
      }
    }
</script>

<style>
    form{
        display: grid;
        grid-template-columns: 1fr 1fr;
    }
    label{
        text-align: right;
        padding: 5px;
    }
</style>

<h1>{caption}</h1>
<form {onsubmit}>
    <span>Default date:</span>
    <div>
        <label><input type="radio" name="date-mode" bind:group={dateMode} value="upload" disabled={submitting} /> Upload date</label>
        <label><input type="radio" name="date-mode" bind:group={dateMode} value="selected" disabled={submitting} /> Selected date</label>
        <input type="date" aria-label="Default selected date" bind:value={defaultDate} required disabled={submitting || dateMode !== 'selected'} />
    </div>

    {#if files.length}
    <span></span>
    <ul>
        {#each files as entry (entry)}
        <li>
            {entry.file.name}
            <label><input type="checkbox" bind:checked={entry.overrideDate} disabled={submitting} /> Override default date</label>
            <input type="date" aria-label="Date for {entry.file.name}" bind:value={entry.date} required disabled={submitting || !entry.overrideDate} />
        </li>
        {/each}
    </ul>
    {/if}

    <span></span>
    <button type="button" onclick={() => fileInput.click()} disabled={submitting}>Select files</button>
    <input type="file" name="file" bind:this={fileInput} onchange={handleFileChange} multiple hidden />

    <label for="upload-description">Description</label>
    <textarea id="upload-description" bind:value={description} name="description" required disabled={submitting}></textarea>

    <span></span>
    <button type="submit" disabled={submitting||!files.length}>{submitting ? 'Uploading…' : 'Start upload'}</button>

    {#if status}
    <p role="status">{status}</p>
    {/if}
</form>

<pre>
    <code>
        {JSON.stringify({target, files: files.map(file => file.name), submitting}, null, 2)}
    </code>
</pre>