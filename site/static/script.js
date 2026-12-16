let selectedCountry = null;

const countries = document.querySelectorAll("svg path[id]");

countries.forEach(country => {
	const code = country.id;
	country.addEventListener("click", () => {
		if (code === selectedCountry) {
		
		   window.location.href = `/pays/${code}`;
		   return;
		}
		

		if (selectedCountry) {

			const oldParts = document.querySelectorAll(
				`svg path[id="${selectedCountry}"]`
			);

			oldParts.forEach(part => {
				part.classList.remove("selected");
			});

		}


		const parts = document.querySelectorAll(
			`svg path[id="${code}"]`
		);


		parts.forEach(part => {
			part.classList.add("selected");
		});


		selectedCountry = code;
	});    
	
});
