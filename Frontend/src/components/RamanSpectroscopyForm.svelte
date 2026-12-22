<script module>
	export const groups = [
		['preparation', 'Sample Preparation', [
			['antibiotic', 'Antibiotic', 'text'],
			['antibiotic_abbreviation', 'Antibiotic abbreviation', 'text'],
			['incubation_duration_min', 'Incubation duration (min)', 'integer'],
			['concentration_mg_per_l', 'Concentration (mg/L)', 'decimal'],
			['growth_expected', 'Growth expected', 'boolean'],
			['experimentator', 'Experimentator', 'text'],
			['raman_spectroscopy_operator', 'Raman spectroscopy operator', 'text'],
			['notes', 'Notes', 'notes'],
		]],
		['setup', 'Experiment Setup', [
			['standard', 'Standard', 'boolean'],
			['standard_intensity', 'Standard intensity', 'boolean'],
			['dark_background', 'Dark background', 'boolean'],
			['reference_sample', 'Reference sample', 'boolean'],
			['interferent_sample', 'Interferent sample', 'boolean'],
			['include', 'Include', 'boolean'],
			['objective', 'Objective', 'text'],
			['measurement_mode', 'Measurement mode', 'text'],
			['laser_wavelength_nm', 'Laser wavelength (nm)', 'integer'],
			['spectral_center_cm_inverse', 'Spectral center (cm⁻¹)', 'decimal'],
			['grating_lines_per_mm', 'Grating (lines/mm)', 'integer'],
			['wavenumber_region_min_cm_inverse', 'Wavenumber region minimum (cm⁻¹)', 'integer'],
			['wavenumber_region_max_cm_inverse', 'Wavenumber region maximum (cm⁻¹)', 'integer'],
			['laser_power_mw', 'Laser power (mW)', 'integer'],
			['integration_time_s', 'Integration time (s)', 'decimal'],
			['subtract_me', 'Subtract me', 'boolean'],
			['theoretical_spectra_count', 'Theoretical number of spectra', 'integer'],
			['medium', 'Medium', 'text'],
			['notes', 'Notes', 'notes'],
		]],
	];
</script>

<script>
	import { untrack } from 'svelte';
	import { post } from '../lib/api.svelte';

	let { experiment, onSave } = $props();

	let data = $state({
		experiment: untrack(() => experiment.id),
		preparation: {},
		setup: {}
	});

	async function onsubmit(ev){
		ev.preventDefault();
		const resp = await post('raman-spectroscopy', data);
		if (resp.ok) onSave(await resp.json());
	}
</script>

<style>
	h3{
		grid-column-end: span 2;
	}
	form{
		display: grid;
		grid-template-columns: 1fr 1fr;
		max-height: 70vh;
		overflow: auto;
	}
	button{
		grid-column: 2;
	}
</style>

<h2>Add Raman Spectroscopy Data</h2>

<form {onsubmit}>
	{#each groups as [group, title, fields] (group)}
		<h3>{title}</h3>
		{#each fields as [key, label, type] (key)}
			<label for={`raman-spectroscopy-${group}-${key}`}>{label}</label>
			{#if type === 'boolean'}
				<select id={`raman-spectroscopy-${group}-${key}`} bind:value={data[group][key]}>
					<option value={null}>N/A</option>
					<option value={true}>Yes</option>
					<option value={false}>No</option>
				</select>
			{:else if type === 'integer' || type === 'decimal'}
				<input id={`raman-spectroscopy-${group}-${key}`} type="number" step={type === 'integer' ? 1 : 'any'} bind:value={data[group][key]} />
			{:else if type === 'notes'}
				<textarea id={`raman-spectroscopy-${group}-${key}`} bind:value={data[group][key]}></textarea>
			{:else}
				<input id={`raman-spectroscopy-${group}-${key}`} type="text" bind:value={data[group][key]} />
			{/if}
		{/each}
	{/each}
	<button type="submit">Save Raman spectroscopy record</button>
</form>